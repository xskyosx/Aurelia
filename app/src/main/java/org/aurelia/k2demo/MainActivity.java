package org.aurelia.k2demo;

import android.app.Activity;
import android.content.Intent;
import android.graphics.Color;
import android.media.AudioManager;
import android.media.AudioTrack;
import android.media.AudioFormat;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.text.InputType;
import android.view.Gravity;
import android.view.View;
import android.widget.Button;
import android.widget.CheckBox;
import android.widget.EditText;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;
import android.widget.Toast;
import java.io.ByteArrayOutputStream;
import java.nio.ByteBuffer;
import java.nio.ByteOrder;
import java.nio.charset.StandardCharsets;
import java.util.Locale;
import java.util.zip.CRC32;

public class MainActivity extends Activity {
    private EditText sourceInput;
    private TextView streamView, statusView, lampView;
    private CheckBox audioCheck;
    private String symbols = "";
    private final Handler handler = new Handler(Looper.getMainLooper());
    private int playIndex = 0;
    private boolean playing = false;
    private AudioTrack activeTrack;
    private final int[] levels = {Color.rgb(18, 23, 34), Color.rgb(74, 94, 122), Color.rgb(130, 157, 190)};
    private final int[] frequencies = {440, 554, 659};

    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        buildUi();
    }

    private void buildUi() {
        ScrollView scroll = new ScrollView(this);
        LinearLayout root = new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        root.setPadding(dp(18), dp(24), dp(18), dp(24));
        root.setBackgroundColor(Color.rgb(10, 14, 23));
        scroll.addView(root);

        TextView title = text("K2 / 013  •  SIGNAL LAB", 23, Color.WHITE, true);
        root.addView(title);
        root.addView(text("Source → framed bytes → 013 symbols → recovered source", 13, 0xFFB6C4D8, false));
        root.addView(gap(16));

        root.addView(text("SOURCE CODE / TEXT", 12, 0xFF8FA9C8, true));
        sourceInput = new EditText(this);
        sourceInput.setText("def k2():\n    return \"013\"\n");
        sourceInput.setTextColor(Color.WHITE);
        sourceInput.setHintTextColor(0xFF8794A8);
        sourceInput.setHint("Paste source code here");
        sourceInput.setGravity(Gravity.TOP | Gravity.START);
        sourceInput.setMinLines(5);
        sourceInput.setTextSize(14);
        sourceInput.setInputType(InputType.TYPE_CLASS_TEXT | InputType.TYPE_TEXT_FLAG_MULTI_LINE | InputType.TYPE_TEXT_FLAG_NO_SUGGESTIONS);
        sourceInput.setBackgroundColor(0xFF1B2638);
        root.addView(sourceInput, new LinearLayout.LayoutParams(-1, dp(150)));

        Button encode = button("ENCODE SOURCE");
        root.addView(encode);
        encode.setOnClickListener(v -> encode());

        root.addView(text("013 SYMBOL STREAM", 12, 0xFF8FA9C8, true));
        streamView = text("Your encoded stream will appear here.", 13, 0xFFE4ECF7, false);
        streamView.setTextIsSelectable(true);
        streamView.setBackgroundColor(0xFF1B2638);
        streamView.setPadding(dp(12), dp(12), dp(12), dp(12));
        root.addView(streamView, new LinearLayout.LayoutParams(-1, dp(120)));

        Button decode = button("DECODE + VERIFY");
        root.addView(decode);
        decode.setOnClickListener(v -> decode());

        audioCheck = new CheckBox(this);
        audioCheck.setText("Play matching audio tones (quiet)");
        audioCheck.setTextColor(Color.WHITE);
        audioCheck.setButtonTintList(android.content.res.ColorStateList.valueOf(0xFF9BBCE8));
        root.addView(audioCheck);

        lampView = text("●  SIGNAL IDLE", 18, Color.WHITE, true);
        lampView.setGravity(Gravity.CENTER);
        lampView.setBackgroundColor(levels[0]);
        LinearLayout.LayoutParams lampParams = new LinearLayout.LayoutParams(-1, dp(86));
        lampParams.topMargin = dp(12);
        root.addView(lampView, lampParams);

        Button fullScreen = button("OPEN FULL-SCREEN SIGNAL LAB");
        root.addView(fullScreen);
        fullScreen.setOnClickListener(v -> {
            if (symbols.isEmpty()) encode();
            if (!symbols.isEmpty()) {
                Intent intent = new Intent(this, FullscreenSignalActivity.class);
                intent.putExtra("symbols", symbols);
                startActivity(intent);
            }
        });

        Button play = button("PLAY SLOW SIGNAL");
        root.addView(play);
        play.setOnClickListener(v -> startPlayback());
        Button stop = button("STOP");
        root.addView(stop);
        stop.setOnClickListener(v -> stopPlayback());

        statusView = text("Ready. Encode a sample to begin.", 13, 0xFFB6C4D8, false);
        root.addView(statusView);
        root.addView(gap(12));
        root.addView(text("Protocol: K2 frame + version + payload length + CRC32. Each byte becomes six base-3 symbols (0, 1, 3). Playback uses slow screen-level changes; audio is optional. This is a data-encoding demo, not a mind-programming system.", 12, 0xFF8794A8, false));
        setContentView(scroll);
    }

    private void encode() {
        try {
            symbols = encodeSource(sourceInput.getText().toString());
            streamView.setText(groupSymbols(symbols));
            statusView.setText(String.format(Locale.US, "Encoded %d UTF-8 bytes into %d symbols. CRC32 added.", sourceInput.getText().toString().getBytes(StandardCharsets.UTF_8).length, symbols.length()));
        } catch (Exception e) { showError(e.getMessage()); }
    }

    private void decode() {
        try {
            if (symbols.isEmpty()) throw new IllegalStateException("Encode source first.");
            String recovered = decodeSource(symbols);
            boolean exact = recovered.equals(sourceInput.getText().toString());
            sourceInput.setText(recovered);
            statusView.setText(exact ? "✓ CRC valid. Exact source reconstruction confirmed." : "Decoded successfully; source text differs from the current editor.");
            Toast.makeText(this, exact ? "Exact match ✓" : "Decoded", Toast.LENGTH_SHORT).show();
        } catch (Exception e) { showError(e.getMessage()); }
    }

    private void startPlayback() {
        if (symbols.isEmpty()) { encode(); if (symbols.isEmpty()) return; }
        stopPlayback();
        playing = true; playIndex = 0;
        statusView.setText("Playing " + symbols.length() + " symbols at 250 ms per symbol. Tap STOP to end.");
        tick();
    }

    private void tick() {
        if (!playing || playIndex >= symbols.length()) {
            stopPlayback();
            statusView.setText("Signal playback complete.");
            return;
        }
        char c = symbols.charAt(playIndex);
        int trit = c == '0' ? 0 : c == '1' ? 1 : 2;
        lampView.setText("●  " + c + "     " + (playIndex + 1) + " / " + symbols.length());
        lampView.setBackgroundColor(levels[trit]);
        if (audioCheck.isChecked()) playTone(frequencies[trit]);
        playIndex++;
        handler.postDelayed(this::tick, 250);
    }

    private void stopPlayback() {
        playing = false;
        handler.removeCallbacksAndMessages(null);
        lampView.setText("●  SIGNAL IDLE");
        lampView.setBackgroundColor(levels[0]);
        if (activeTrack != null) { try { activeTrack.stop(); } catch (Exception ignored) {} activeTrack.release(); activeTrack = null; }
    }

    private void playTone(int frequency) {
        if (activeTrack != null) { try { activeTrack.stop(); } catch (Exception ignored) {} activeTrack.release(); }
        final int sampleRate = 8000;
        final int count = 1200;
        short[] samples = new short[count];
        for (int i = 0; i < count; i++) {
            double envelope = Math.min(1.0, Math.min(i / 80.0, (count - i) / 100.0));
            samples[i] = (short)(Math.sin(2.0 * Math.PI * frequency * i / sampleRate) * 2200 * envelope);
        }
        AudioTrack track = new AudioTrack(AudioManager.STREAM_MUSIC, sampleRate,
                AudioFormat.CHANNEL_OUT_MONO, AudioFormat.ENCODING_PCM_16BIT,
                count * 2, AudioTrack.MODE_STATIC);
        activeTrack = track;
        track.write(samples, 0, samples.length);
        track.play();
        handler.postDelayed(() -> {
            if (activeTrack == track) {
                try { track.stop(); } catch (Exception ignored) {}
                track.release();
                activeTrack = null;
            }
        }, 180);
    }

    private String encodeSource(String source) {
        byte[] payload = source.getBytes(StandardCharsets.UTF_8);
        ByteBuffer frame = ByteBuffer.allocate(2 + 1 + 4 + payload.length + 4).order(ByteOrder.BIG_ENDIAN);
        frame.put((byte)'K').put((byte)'2').put((byte)1).putInt(payload.length).put(payload);
        CRC32 crc = new CRC32();
        crc.update(frame.array(), 0, frame.position());
        frame.putInt((int)crc.getValue());
        return encodeBytes(frame.array());
    }

    private String encodeBytes(byte[] data) {
        StringBuilder out = new StringBuilder();
        for (byte b : data) {
            int value = b & 0xFF;
            char[] digits = new char[6];
            for (int i = 5; i >= 0; i--) { int d = value % 3; digits[i] = d == 0 ? '0' : d == 1 ? '1' : '3'; value /= 3; }
            out.append(digits);
        }
        return out.toString();
    }

    private String decodeSource(String stream) {
        byte[] frame = decodeBytes(stream);
        if (frame.length < 11 || frame[0] != 'K' || frame[1] != '2' || frame[2] != 1) throw new IllegalArgumentException("Invalid K2 frame header.");
        ByteBuffer b = ByteBuffer.wrap(frame).order(ByteOrder.BIG_ENDIAN);
        b.position(3);
        int length = b.getInt();
        if (length < 0 || frame.length != 11 + length) throw new IllegalArgumentException("Frame length mismatch.");
        CRC32 crc = new CRC32(); crc.update(frame, 0, frame.length - 4);
        long expected = Integer.toUnsignedLong(ByteBuffer.wrap(frame, frame.length - 4, 4).order(ByteOrder.BIG_ENDIAN).getInt());
        if (crc.getValue() != expected) throw new IllegalArgumentException("CRC32 check failed: stream corrupted.");
        return new String(frame, 7, length, StandardCharsets.UTF_8);
    }

    private byte[] decodeBytes(String stream) {
        if (stream.isEmpty() || stream.length() % 6 != 0) throw new IllegalArgumentException("Symbol count must be divisible by six.");
        ByteArrayOutputStream out = new ByteArrayOutputStream();
        for (int i = 0; i < stream.length(); i += 6) {
            int value = 0;
            for (int j = 0; j < 6; j++) {
                char c = stream.charAt(i + j);
                int digit = c == '0' ? 0 : c == '1' ? 1 : c == '3' ? 2 : -1;
                if (digit < 0) throw new IllegalArgumentException("Only symbols 0, 1 and 3 are valid.");
                value = value * 3 + digit;
            }
            if (value > 255) throw new IllegalArgumentException("Invalid trit group exceeds byte range.");
            out.write(value);
        }
        return out.toByteArray();
    }

    private String groupSymbols(String value) {
        StringBuilder s = new StringBuilder();
        for (int i = 0; i < value.length(); i++) {
            if (i > 0 && i % 6 == 0) s.append(' ');
            s.append(value.charAt(i));
        }
        return s.toString();
    }

    private void showError(String message) {
        statusView.setText("Error: " + message);
        Toast.makeText(this, message, Toast.LENGTH_LONG).show();
    }

    private TextView text(String value, int size, int color, boolean bold) {
        TextView t = new TextView(this); t.setText(value); t.setTextSize(size); t.setTextColor(color);
        if (bold) t.setTypeface(null, 1); t.setPadding(0, dp(7), 0, dp(7)); return t;
    }
    private Button button(String value) {
        Button b = new Button(this); b.setText(value); b.setTextColor(Color.WHITE); b.setBackgroundTintList(android.content.res.ColorStateList.valueOf(0xFF304A69));
        LinearLayout.LayoutParams p = new LinearLayout.LayoutParams(-1, dp(52)); p.topMargin = dp(8); p.bottomMargin = dp(8); b.setLayoutParams(p); return b;
    }
    private View gap(int h) { View v = new View(this); v.setLayoutParams(new LinearLayout.LayoutParams(1, dp(h))); return v; }
    private int dp(int v) { return (int)(v * getResources().getDisplayMetrics().density + 0.5f); }

    @Override protected void onDestroy() { stopPlayback(); super.onDestroy(); }
}
