// PC4 step 10 (BAR.md "The PC4 test"): a window whose words UI Automation can't see. Swing paints every word itself and,
// with the Java Access Bridge off (Windows' default), tells UI Automation nothing, so Kairu's "read" must fall back to a
// picture of the window and Windows' OCR. Run: "C:\Program Files\Java\jdk-21.0.12.1\bin\javaw.exe" tools\OcrTestWindow.java
// The title has no "Kairu" in it on purpose (Kairu never reads its own windows). Close it when done.

import java.awt.*;
import javax.swing.*;

public class OcrTestWindow {
    public static void main(String[] args) {
        SwingUtilities.invokeLater(() -> {
            JFrame frame = new JFrame("Bakery Launcher");
            JPanel panel = new JPanel() {
                @Override
                protected void paintComponent(Graphics g) {
                    super.paintComponent(g);
                    Graphics2D g2 = (Graphics2D) g;
                    g2.setRenderingHint(RenderingHints.KEY_TEXT_ANTIALIASING, RenderingHints.VALUE_TEXT_ANTIALIAS_ON);
                    g2.setColor(Color.WHITE);
                    g2.fillRect(0, 0, getWidth(), getHeight());
                    g2.setColor(Color.BLACK);
                    g2.setFont(new Font("Segoe UI", Font.BOLD, 30));
                    g2.drawString("Fresh Bakes Hyderabad", 40, 70);
                    g2.setFont(new Font("Segoe UI", Font.PLAIN, 24));
                    g2.drawString("Today: Osmania biscuits and Qubani ka meetha", 40, 130);
                    g2.drawString("Open from 8 AM to 10 PM", 40, 175);
                    g2.setColor(new Color(225, 230, 240));
                    g2.fillRoundRect(40, 220, 200, 56, 14, 14);
                    g2.fillRoundRect(280, 220, 200, 56, 14, 14);
                    g2.setColor(Color.BLACK);
                    g2.drawString("Show menu", 75, 257);
                    g2.drawString("Settings", 330, 257);
                }
            };
            frame.setContentPane(panel);
            frame.setSize(720, 360);
            frame.setLocation(120, 120);
            frame.setDefaultCloseOperation(JFrame.EXIT_ON_CLOSE);
            frame.setVisible(true);
        });
    }
}
