package com.kairu.phone

import android.content.Context
import androidx.compose.runtime.mutableStateListOf
import androidx.compose.runtime.mutableStateOf
import com.kairu.phone.store.ChatLine
import com.kairu.phone.store.Store
import com.kairu.phone.link.Link
import com.kairu.phone.link.LinkError
import com.kairu.phone.link.Relay
import com.kairu.phone.link.RelayError
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.delay
import kotlinx.coroutines.isActive
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext

/**
 * The phone's side of Kairu Link (PHONE.md, D1). Everything it sends is a request: the PC's Guardian decides
 * what, if anything, happens. Everything it receives is text to show; the phone acts on none of it.
 */
class Session(context: Context) {
    val store = Store(context.applicationContext)
    val paired = mutableStateOf(store.paired)
    val lines = mutableStateListOf<ChatLine>().apply { addAll(store.chat()) }
    val gate = mutableStateOf("Connecting")  // Connecting, Listening, or why it can't
    val waiting = mutableStateOf(false)  // a question is on its way, and no answer has come yet

    private fun now() = System.currentTimeMillis()

    private fun add(line: ChatLine) {
        store.addChat(line)
        lines.add(line)
    }

    // --- pairing ----------------------------------------------------------------------------------------

    /** Pair with the PC from its QR code's text and its 6-digit code. Null when paired, or why not. */
    suspend fun pair(offerText: String, code: String, name: String): String? = withContext(Dispatchers.IO) {
        try {
            val offer = Link.readOffer(offerText)
            if (offer.expires * 1000 < now()) return@withContext "That pairing code has run out. Run kairu device pair again."
            if (!Regex("\\d{6}").matches(code)) return@withContext "The code is the 6 digits your PC shows next to the QR code."
            val cleanName = name.trim().ifEmpty { "My phone" }.take(40)
            val me = store.identity()
            val relay = Relay(offer.relay)
            val since = now() / 1000 - 5
            relay.publish(offer.topic, Link.pairRequest(me, offer, code, cleanName, now()))
            val deadline = now() + 60_000
            var topic: String? = null
            while (topic == null && now() < deadline) {
                try {
                    relay.listen(offer.topic, since, keepGoing = { topic == null && now() < deadline }) { event ->
                        if (topic != null || Link.senderOf(event.message) == me.id) return@listen
                        try {
                            val message = Link.open(event.message, me, offer.pc, now())
                            topic = Link.pairedTopic(message, offer.pc)
                        } catch (error: LinkError) {
                            // something else on the pairing topic
                        }
                    }
                } catch (error: RelayError) {
                    delay(2000)
                }
            }
            val found = topic ?: return@withContext "Your PC didn't confirm. Check the 6-digit code, and that kairu device pair is still waiting."
            store.savePairing(offer.pc, offer.relay, found, cleanName, now() / 1000)
            withContext(Dispatchers.Main) {
                paired.value = true
                lines.clear()
                add(ChatLine("note", "Paired with your PC. Ask Kairu anything, or say status.", now()))
            }
            null
        } catch (error: LinkError) {
            error.message
        } catch (error: RelayError) {
            "Can't reach the Gate: ${error.message}. Check the internet and try again."
        } catch (error: Exception) {
            "Pairing didn't work (${error.javaClass.simpleName})."
        }
    }

    fun unpair() {
        store.forgetPairing()
        lines.clear()
        paired.value = false
    }

    // --- talking to Kairu -------------------------------------------------------------------------------

    /** Send what the owner typed: "status" asks how the PC is; anything else is a question for Kairu. Null, or why not. */
    suspend fun send(text: String): String? {
        val words = text.trim()
        if (words.isEmpty()) return "Type something first."
        val pc = store.pc() ?: return "This phone isn't paired."
        val isStatus = words.equals("status", ignoreCase = true)
        return withContext(Dispatchers.IO) {
            try {
                val envelope = Link.seal(store.identity(), pc, if (isStatus) "status" else "ask", if (isStatus) "" else words, now())
                Relay(store.relay).publish(store.topic, envelope)
                store.lastSent = envelope
                withContext(Dispatchers.Main) {
                    add(ChatLine("you", words, now()))
                    waiting.value = true
                }
                null
            } catch (error: LinkError) {
                error.message
            } catch (error: RelayError) {
                "Not sent: ${error.message}."
            }
        }
    }

    /** For the gate test: the last message again, unchanged. The PC refuses it as a replay and doesn't answer. */
    suspend fun replayLast(): String? {
        val last = store.lastSent ?: return "Nothing sent yet."
        return withContext(Dispatchers.IO) {
            try {
                Relay(store.relay).publish(store.topic, last)
                withContext(Dispatchers.Main) {
                    add(ChatLine("note", "Sent your last message again, unchanged (a replay test). Your PC should ignore it.", now()))
                }
                null
            } catch (error: RelayError) {
                "Not sent: ${error.message}."
            }
        }
    }

    /** Reads the Gate while the app is open, until the scope ends. */
    suspend fun listen(scope: CoroutineScope) = withContext(Dispatchers.IO) {
        var wait = 2000L
        val seenEvents = HashSet<String>()
        while (scope.isActive && store.paired) {
            val pc = store.pc() ?: return@withContext
            val me = store.identity()
            try {
                withContext(Dispatchers.Main) { gate.value = "Listening" }
                Relay(store.relay).listen(store.topic, store.since, keepGoing = { scope.isActive && store.paired }) { event ->
                    if (!seenEvents.add(event.id)) return@listen
                    if (event.time > store.since) store.since = event.time
                    if (Link.senderOf(event.message) == me.id) return@listen  // this phone's own message
                    try {
                        val message = Link.open(event.message, me, pc, now())
                        if (!store.firstSight(message.nonce, now())) return@listen  // a replay, or read again
                        val line = ChatLine("kairu", message.body.ifEmpty { "(${message.type})" }, now())
                        scope.launchMain {
                            add(line)
                            waiting.value = false
                        }
                    } catch (error: LinkError) {
                        if (Link.senderOf(event.message) == pc.id) {
                            scope.launchMain { add(ChatLine("note", "Refused a message from your PC: ${error.message}.", now())) }
                        }
                    }
                }
                wait = 2000L
            } catch (error: RelayError) {
                withContext(Dispatchers.Main) { gate.value = "Can't reach the Gate" }
                delay(wait)
                wait = minOf(wait * 2, 60_000L)
            }
        }
    }
}

private fun CoroutineScope.launchMain(block: () -> Unit) {
    launch(Dispatchers.Main) { block() }
}
