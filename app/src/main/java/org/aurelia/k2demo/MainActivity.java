package org.aurelia.k2demo;

import android.app.Activity;
import android.content.Intent;
import android.net.Uri;
import android.database.Cursor;
import android.provider.OpenableColumns;
import java.io.InputStream;
import java.io.ByteArrayOutputStream;
import java.security.MessageDigest;
import java.util.zip.ZipEntry;
import java.util.zip.ZipInputStream;
import android.graphics.Color;
import android.animation.ValueAnimator;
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
    private KaleidoscopeView homeKaleidoscope;
    private ValueAnimator idleAnimator;
    private CheckBox audioCheck;
    private TextView importInfo;
    private static final int PICK_FILE = 7013;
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
        root.addView(gap(10));
        homeKaleidoscope = new KaleidoscopeView(this);
        homeKaleidoscope.setCaption("AURÉLIA • 013 KALEIDOSCOPE");
        LinearLayout.LayoutParams kaleidoParams = new LinearLayout.LayoutParams(-1, dp(190));
        kaleidoParams.bottomMargin = dp(14);
        root.addView(homeKaleidoscope, kaleidoParams);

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

        Button importFile = button("IMPORT FILE  •  DOCUMENT / ZIP / ISO / MEDIA");
        root.addView(importFile);
        importFile.setOnClickListener(v -> openFilePicker());
        importInfo = text("No file imported yet.", 12, 0xFFB6C4D8, false);
        importInfo.setBackgroundColor(0xFF1B2638);
        importInfo.setPadding(dp(12), dp(12), dp(12), dp(12));
        root.addView(importInfo);

        root.addView(text("013 SYMBOL STREAM", 12, 0xFF8FA9C8, true));
        streamView = text("Your encoded stream will appear here.", 13, 0xFFE4ECF7, false);
        streamView.setTextIsSelectable(true);
        streamView.setBackgroundColor(0xFF1B2638);
        streamView.setPadding(dp(12), dp(12), dp(12), dp(12));
        root.addView(streamView, new LinearLayout.LayoutParams(-1, dp(120)));

        Button decode = button("DECODE + VERIFY");
        root.addView(decode);
        decode.setOnClickListener(v -> decode());

        Button magicEye = button("OPEN STREAM-LINKED MAGIC EYE");
        root.addView(magicEye);
        magicEye.setOnClickListener(v -> {
            if (symbols.isEmpty()) encode();
            if (!symbols.isEmpty()) {
                Intent intent = new Intent(this, MagicEyeActivity.class);
                intent.putExtra("symbols", symbols);
                startActivity(intent);
            }
        });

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
        idleAnimator = ValueAnimator.ofFloat(0f, 1f);
        idleAnimator.setDuration(12000);
        idleAnimator.setRepeatCount(ValueAnimator.INFINITE);
        idleAnimator.setRepeatMode(ValueAnimator.REVERSE);
        idleAnimator.addUpdateListener(a -> homeKaleidoscope.setProgress((Float)a.getAnimatedValue()));
        idleAnimator.start();
    }


    private void openFilePicker() {
        Intent intent = new Intent(Intent.ACTION_OPEN_DOCUMENT);
        intent.addCategory(Intent.CATEGORY_OPENABLE);
        intent.setType("*/*");
        intent.putExtra(Intent.EXTRA_ALLOW_MULTIPLE, false);
        startActivityForResult(intent, PICK_FILE);
    }

    @Override protected void onActivityResult(int requestCode, int resultCode, Intent data) {
        super.onActivityResult(requestCode, resultCode, data);
        if (requestCode != PICK_FILE || resultCode != RESULT_OK || data == null || data.getData() == null) return;
        Uri uri = data.getData();
        new Thread(() -> inspectImportedFile(uri)).start();
    }

    private void inspectImportedFile(Uri uri) {
        String name = "unnamed";
        String mime = getContentResolver().getType(uri);
        long declaredSize = -1;
        try (Cursor cursor = getContentResolver().query(uri, null, null, null, null)) {
            if (cursor != null && cursor.moveToFirst()) {
                int ni = cursor.getColumnIndex(OpenableColumns.DISPLAY_NAME);
                int si = cursor.getColumnIndex(OpenableColumns.SIZE);
                if (ni >= 0) name = cursor.getString(ni);
                if (si >= 0 && !cursor.isNull(si)) declaredSize = cursor.getLong(si);
            }
        } catch (Exception ignored) {}

        try {
            MessageDigest digest = MessageDigest.getInstance("SHA-256");
            long bytes = 0;
            byte[] head = new byte[32774];
            int headCount = 0;
            byte[] buffer = new byte[64 * 1024];
            try (InputStream in = getContentResolver().openInputStream(uri)) {
                if (in == null) throw new IllegalStateException("Android could not open this file.");
                int n;
                while ((n = in.read(buffer)) != -1) {
                    digest.update(buffer, 0, n);
                    bytes += n;
                    if (headCount < head.length) {
                        int copy = Math.min(n, head.length - headCount);
                        System.arraycopy(buffer, 0, head, headCount, copy);
                        headCount += copy;
                    }
                }
            }
            String kind = detectFileKind(name, mime, head, headCount);
            String sha = hex(digest.digest());
            String zipListing = "";
            if ("ZIP archive".equals(kind)) zipListing = inspectZipEntries(uri);
            final String fileName = name;
            final String fileMime = mime == null ? "unknown" : mime;
            final long actualBytes = bytes;
            final long expectedBytes = declaredSize;
            final String fileKind = kind;
            final String hash = sha;
            final String entries = zipListing;
            runOnUiThread(() -> {
                String info = "Imported: " + fileName + "\nType: " + fileKind +
                    "\nMIME: " + fileMime + "\nSize: " + actualBytes + " bytes" +
                    (expectedBytes >= 0 ? " (provider reports " + expectedBytes + ")" : "") +
                    "\nSHA-256: " + hash +
                    "\nOriginal preserved via Android document URI. K2 has not modified or executed it.";
                if (!entries.isEmpty()) info += "\n\nZIP entries (first 40):\n" + entries;
                importInfo.setText(info);
                statusView.setText("File inspected successfully. Binary-safe streaming hash complete.");
                if (isTextLike(fileName, fileMime) && actualBytes <= 1024 * 1024) {
                    try {
                        String content;
                        try (InputStream in = getContentResolver().openInputStream(uri);
                             ByteArrayOutputStream out = new ByteArrayOutputStream()) {
                            if (in == null) throw new IllegalStateException("File unavailable.");
                            byte[] b = new byte[8192]; int n;
                            while ((n = in.read(b)) != -1) out.write(b, 0, n);
                            content = new String(out.toByteArray(), StandardCharsets.UTF_8);
                        }
                        sourceInput.setText(content);
                        statusView.setText("Text file imported into source editor. Encode it when ready.");
                    } catch (Exception ex) {
                        statusView.setText("File inspected; text preview unavailable: " + ex.getMessage());
                    }
                }
            });
        } catch (Exception e) {
            runOnUiThread(() -> importInfo.setText("Import failed: " + e.getMessage()));
        }
    }

    private String detectFileKind(String name, String mime, byte[] h, int n) {
        String lower = name.toLowerCase(Locale.ROOT);
        if (n >= 4 && h[0] == 'P' && h[1] == 'K') return "ZIP archive";
        if (n >= 32774 && h[32769] == 'C' && h[32770] == 'D' && h[32771] == '0' && h[32772] == '0' && h[32773] == '1') return "ISO-9660 disk image";
        if (lower.endsWith(".iso")) return "ISO disk image (extension; signature not confirmed)";
        if (lower.endsWith(".zip") || "application/zip".equals(mime)) return "ZIP archive (extension/MIME; signature not confirmed)";
        if (lower.endsWith(".pdf") || (n >= 4 && h[0] == '%' && h[1] == 'P' && h[2] == 'D' && h[3] == 'F')) return "PDF document";
        if (lower.endsWith(".png") || (n >= 8 && (h[0]&255)==137 && h[1]=='P' && h[2]=='N' && h[3]=='G')) return "PNG image";
        if (lower.endsWith(".jpg") || lower.endsWith(".jpeg") || (n >= 3 && (h[0]&255)==255 && (h[1]&255)==216 && (h[2]&255)==255)) return "JPEG image";
        if (lower.endsWith(".mp3") || (n >= 3 && h[0]=='I' && h[1]=='D' && h[2]=='3')) return "MP3 audio";
        if (lower.endsWith(".mp4") || lower.endsWith(".m4v")) return "MP4 video/container";
        if (isTextLike(name, mime)) return "Text / source file";
        return mime == null ? "Unknown / binary file" : "File (" + mime + ")";
    }

    private boolean isTextLike(String name, String mime) {
        String lower = name.toLowerCase(Locale.ROOT);
        return (mime != null && (mime.startsWith("text/") || mime.equals("application/json") || mime.equals("application/xml"))) ||
            lower.endsWith(".txt") || lower.endsWith(".py") || lower.endsWith(".java") ||
            lower.endsWith(".js") || lower.endsWith(".ts") || lower.endsWith(".json") ||
            lower.endsWith(".xml") || lower.endsWith(".md") || lower.endsWith(".csv") ||
            lower.endsWith(".html") || lower.endsWith(".css") || lower.endsWith(".sh");
    }

    private String inspectZipEntries(Uri uri) {
        StringBuilder result = new StringBuilder();
        int count = 0;
        try (InputStream raw = getContentResolver().openInputStream(uri);
             ZipInputStream zip = new ZipInputStream(raw)) {
            if (zip == null) return "";
            ZipEntry entry;
            long expandedBudget = 8L * 1024L * 1024L;
            byte[] drain = new byte[8192];
            while ((entry = zip.getNextEntry()) != null && count < 40 && expandedBudget > 0) {
                result.append(entry.isDirectory() ? "[DIR] " : "[FILE] ")
                    .append(entry.getName());
                if (entry.getSize() >= 0) result.append("  •  ").append(entry.getSize()).append(" bytes");
                result.append('\n');
                count++;
                int read;
                while ((read = zip.read(drain)) != -1) {
                    expandedBudget -= read;
                    if (expandedBudget <= 0) {
                        result.append("… entry scan stopped at the 8 MiB safety budget.");
                        break;
                    }
                }
                if (expandedBudget > 0) zip.closeEntry();
                else break;
            }
            if (count == 0) result.append("(No readable entries; archive may be unsupported or damaged.)");
            else if (count == 40) result.append("… listing capped at 40 entries.");
            else if (expandedBudget <= 0) result.append("\nArchive inspection capped to limit decompression.");
        } catch (Exception e) {
            result.append("Could not list entries: ").append(e.getMessage());
        }
        return result.toString();
    }

    private String hex(byte[] bytes) {
        StringBuilder s = new StringBuilder(bytes.length * 2);
        for (byte b : bytes) s.append(String.format(Locale.US, "%02x", b & 0xff));
        return s.toString();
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
        homeKaleidoscope.setSymbol(trit);
        if (audioCheck.isChecked()) playTone(frequencies[trit]);
        playIndex++;
        handler.postDelayed(this::tick, 250);
    }

    private void stopPlayback() {
        playing = false;
        handler.removeCallbacksAndMessages(null);
        lampView.setText("●  SIGNAL IDLE");
        lampView.setBackgroundColor(levels[0]);
        if (homeKaleidoscope != null) homeKaleidoscope.setSymbol(0);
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

    @Override protected void onDestroy() { stopPlayback(); if (idleAnimator != null) idleAnimator.cancel(); super.onDestroy(); }
}
