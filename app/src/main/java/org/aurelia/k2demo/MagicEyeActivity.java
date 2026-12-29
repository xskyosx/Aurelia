package org.aurelia.k2demo;

import android.app.Activity;
import android.graphics.Bitmap;
import android.graphics.Canvas;
import android.graphics.Color;
import android.graphics.Paint;
import android.graphics.Matrix;
import android.os.Bundle;
import android.view.Gravity;
import android.view.MotionEvent;
import android.view.View;
import android.widget.ArrayAdapter;
import android.widget.Button;
import android.widget.ImageView;
import android.widget.LinearLayout;
import android.widget.SeekBar;
import android.widget.Spinner;
import android.widget.TextView;
import java.util.Random;
import java.nio.ByteBuffer;
import java.nio.ByteOrder;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.Locale;
import java.util.zip.CRC32;

/** Static random-dot autostereogram chamber. No flashing or animated depth changes. */
public class MagicEyeActivity extends Activity {
    private ImageView preview;
    private Spinner shape;
    private SeekBar depth, density;
    private TextView status, inspector;
    private int generation = 0;
    private String symbols = "";

    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        symbols = getIntent().getStringExtra("symbols");
        if (symbols == null) symbols = "";
        getWindow().setStatusBarColor(0xFF070A16);
        getWindow().setNavigationBarColor(0xFF070A16);
        buildUi();
        regenerate();
    }

    /* K2 trits modulate stereogram depth; the encoded source remains unchanged. */

    private void buildUi() {
        LinearLayout root = new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        root.setPadding(dp(18), dp(18), dp(18), dp(18));
        root.setBackgroundColor(0xFF070A16);

        TextView brand = label("AURÉLIA  //  K2·013", 13, 0xFF49E8FF, true);
        root.addView(brand);
        root.addView(label("MAGIC EYE CHAMBER", 25, Color.WHITE, true));
        root.addView(label("FOCUS  ·  RELAX  ·  DISCOVER", 12, 0xFFB68CFF, true));

        preview = new ImageView(this);
        preview.setBackgroundColor(0xFF10172A);
        preview.setScaleType(ImageView.ScaleType.FIT_CENTER);
        LinearLayout.LayoutParams imageParams = new LinearLayout.LayoutParams(-1, 0, 1f);
        imageParams.topMargin = dp(16);
        imageParams.bottomMargin = dp(12);
        root.addView(preview, imageParams);

        inspector = label("Tap the pattern to inspect its encoded K2/013 symbol.", 12, 0xFFE4B7FF, false);
        inspector.setBackgroundColor(0xFF111C30);
        inspector.setPadding(dp(10), dp(9), dp(10), dp(9));
        root.addView(inspector);
        preview.setOnTouchListener((view, event) -> {
            if (event.getActionMasked() == MotionEvent.ACTION_UP) inspectPatternPoint(event.getX(), event.getY());
            return true;
        });

        root.addView(label("TRIT DEPTH KEY   •   0 LOW   /   1 MID   /   3 HIGH", 11, 0xFF49E8FF, true));
        root.addView(label("HIDDEN 3D OBJECT", 12, 0xFF49E8FF, true));
        shape = new Spinner(this);
        String[] shapes = {"Möbius-inspired loop", "Sphere", "Cube", "Pyramid", "K2 / 013 glyph"};
        ArrayAdapter<String> adapter = new ArrayAdapter<>(this, android.R.layout.simple_spinner_dropdown_item, shapes);
        shape.setAdapter(adapter);
        root.addView(shape, new LinearLayout.LayoutParams(-1, dp(48)));

        root.addView(label("DEPTH STRENGTH", 12, 0xFFB68CFF, true));
        depth = slider(root, 55);
        root.addView(label("PATTERN DENSITY", 12, 0xFF49E8FF, true));
        density = slider(root, 50);

        Button make = button("REGENERATE MAGIC EYE");
        root.addView(make);
        make.setOnClickListener(v -> regenerate());
        Button verify = button("VERIFY K2 FRAME + GENERATE SHA-256 FINGERPRINT");
        root.addView(verify);
        verify.setOnClickListener(v -> verifyFrame());
        status = label("Static stereogram • no flashing • generated locally", 11, 0xFF91A5C5, false);
        root.addView(status);
        root.addView(label("Tip: relax your focus beyond the image; never strain. The verification button checks the frame CRC and computes a SHA-256 payload fingerprint.", 11, 0xFF91A5C5, false));
        setContentView(root);
    }

    private SeekBar slider(LinearLayout root, int initial) {
        SeekBar bar = new SeekBar(this);
        bar.setMax(100);
        bar.setProgress(initial);
        root.addView(bar, new LinearLayout.LayoutParams(-1, dp(38)));
        return bar;
    }

    private void regenerate() {
        if (preview == null || shape == null) return;
        int w = 720, h = 440;
        int[] pixels = makeStereogram(w, h, shape.getSelectedItemPosition(),
            depth.getProgress(), density.getProgress(), 0x0135A7L + (++generation * 7919L));
        Bitmap bitmap = Bitmap.createBitmap(pixels, w, h, Bitmap.Config.ARGB_8888);
        preview.setImageBitmap(bitmap);
        status.setText("FRAME " + generation + "  •  " + w + "×" + h +
            (symbols.isEmpty() ? "  •  demo pattern" : "  •  linked to " + symbols.length() + " K2/013 trits"));
    }

    private void inspectPatternPoint(float viewX, float viewY) {
        if (symbols.isEmpty() || preview.getDrawable() == null) {
            inspector.setText("Demo pattern selected — encode a source stream to inspect real K2/013 symbols.");
            return;
        }
        Matrix inverse = new Matrix();
        if (!preview.getImageMatrix().invert(inverse)) return;
        float[] point = {viewX, viewY};
        inverse.mapPoints(point);
        int imageX = Math.round(point[0]);
        int imageY = Math.round(point[1]);
        int imageW = preview.getDrawable().getIntrinsicWidth();
        int imageH = preview.getDrawable().getIntrinsicHeight();
        if (imageX < 0 || imageY < 0 || imageX >= imageW || imageY >= imageH) return;

        int columns = 48;
        int cellW = Math.max(1, imageW / columns);
        int cellH = Math.max(1, imageH / 32);
        int cell = (imageY / cellH) * columns + (imageX / cellW);
        int symbolIndex = cell % symbols.length();
        int byteIndex = symbolIndex / 6;
        int groupStart = byteIndex * 6;
        int groupEnd = Math.min(groupStart + 6, symbols.length());
        String byteSymbols = symbols.substring(groupStart, groupEnd);
        char trit = symbols.charAt(symbolIndex);
        String depthName = trit == '0' ? "LOW" : trit == '1' ? "MID" : "HIGH";
        inspector.setText("PIXEL " + imageX + ", " + imageY +
            "  •  STREAM SYMBOL " + symbolIndex +
            "  •  TRIT " + trit + " (" + depthName + ")" +
            "  •  FRAME BYTE " + byteIndex + " = " + byteSymbols);
    }

    private void verifyFrame() {
        if (symbols.isEmpty()) {
            status.setText("No linked stream. Return to the encoder and create a K2/013 frame first.");
            return;
        }
        try {
            byte[] frame = decodeSymbolBytes(symbols);
            if (frame.length < 11 || frame[0] != 'K' || frame[1] != '2' || frame[2] != 1) {
                throw new IllegalArgumentException("K2 header or version is invalid.");
            }
            ByteBuffer header = ByteBuffer.wrap(frame).order(ByteOrder.BIG_ENDIAN);
            header.position(3);
            int payloadLength = header.getInt();
            if (payloadLength < 0 || frame.length != 11L + payloadLength) {
                throw new IllegalArgumentException("Declared payload length does not match decoded frame.");
            }
            CRC32 crc = new CRC32();
            crc.update(frame, 0, frame.length - 4);
            long storedCrc = Integer.toUnsignedLong(ByteBuffer.wrap(frame, frame.length - 4, 4)
                .order(ByteOrder.BIG_ENDIAN).getInt());
            if (crc.getValue() != storedCrc) {
                throw new IllegalArgumentException("CRC32 mismatch — frame may be corrupted.");
            }
            byte[] payload = new byte[payloadLength];
            System.arraycopy(frame, 7, payload, 0, payloadLength);
            byte[] digest = MessageDigest.getInstance("SHA-256").digest(payload);
            String fingerprint = hex(digest);
            status.setText("FRAME VALID  •  CRC32 OK  •  " + payloadLength + " payload bytes\nSHA-256  " + fingerprint);
            inspector.setText("Integrity verified. Fingerprint is for the recovered payload; the original 013 stream is unchanged.");
        } catch (Exception error) {
            status.setText("VERIFICATION FAILED  •  " + error.getMessage());
            inspector.setText("Do not trust this frame until its header, length and CRC32 pass.");
        }
    }

    private byte[] decodeSymbolBytes(String stream) {
        if (stream.length() == 0 || stream.length() % 6 != 0) {
            throw new IllegalArgumentException("Symbol count must be divisible by six.");
        }
        byte[] result = new byte[stream.length() / 6];
        for (int i = 0; i < stream.length(); i += 6) {
            int value = 0;
            for (int j = 0; j < 6; j++) {
                char symbol = stream.charAt(i + j);
                int digit = symbol == '0' ? 0 : symbol == '1' ? 1 : symbol == '3' ? 2 : -1;
                if (digit < 0) throw new IllegalArgumentException("Invalid symbol at index " + (i + j) + ".");
                value = value * 3 + digit;
            }
            if (value > 255) throw new IllegalArgumentException("Invalid byte group at symbol " + i + ".");
            result[i / 6] = (byte)value;
        }
        return result;
    }

    private String hex(byte[] bytes) {
        StringBuilder out = new StringBuilder(bytes.length * 2);
        for (byte value : bytes) out.append(String.format(Locale.US, "%02x", value & 0xff));
        return out.toString();
    }

    private int[] makeStereogram(int w, int h, int object, int depthStrength, int density, long seed) {
        int[] out = new int[w * h];
        Random random = new Random(seed ^ (symbols.isEmpty() ? 0L : symbols.hashCode()));
        int period = 42 + (100 - density) * 58 / 100;
        int eye = Math.max(90, w / 5);
        int maxShift = 5 + depthStrength * 24 / 100;
        int[] texture = new int[period * h];
        int[] palette = {0xFF071426, 0xFF123B61, 0xFF176B83, 0xFF5B3D91,
            0xFFB14D9A, 0xFF24B8C6, 0xFF8CE7F2, 0xFFE4B7FF};
        for (int i = 0; i < texture.length; i++) texture[i] = palette[random.nextInt(palette.length)];

        for (int y = 0; y < h; y++) {
            int[] parent = new int[w];
            for (int x = 0; x < w; x++) parent[x] = x;
            for (int x = 0; x < w - eye; x++) {
                float z = depthAt(x, y, w, h, object);
                int separation = eye - Math.round(z * maxShift);
                int left = x - separation / 2;
                int right = left + separation;
                if (left >= 0 && right < w && right > left) {
                    int a = find(parent, left), b = find(parent, right);
                    if (a != b) parent[b] = a;
                }
            }
            int[] rowColor = new int[w];
            for (int x = 0; x < w; x++) {
                int root = find(parent, x);
                if (root == x) rowColor[x] = texture[y * period + (x % period)];
                else rowColor[x] = rowColor[root];
                out[y * w + x] = rowColor[x];
            }
        }
        return out;
    }

    private float depthAt(int x, int y, int w, int h, int object) {
        float nx = (x - w * .5f) / (w * .5f);
        float ny = (y - h * .5f) / (h * .5f);
        float d = 0f;
        switch (object) {
            case 1: // sphere
                float r2 = nx * nx + ny * ny;
                if (r2 < .48f) d = (float)Math.sqrt(1f - r2 / .48f);
                break;
            case 2: // cube-like stepped silhouette
                if (Math.abs(nx) < .48f && Math.abs(ny) < .48f) d = .72f + .18f * (1f - Math.max(Math.abs(nx), Math.abs(ny)) / .48f);
                break;
            case 3: // pyramid
                if (Math.abs(nx) + Math.abs(ny) * .9f < .72f) d = 1f - (Math.abs(nx) + Math.abs(ny) * .9f) / .72f;
                break;
            case 4: // K2 / 013 glyph-inspired three-lobed mark
                float a = (float)Math.atan2(ny, nx);
                float glyphRadius = (float)Math.sqrt(nx * nx + ny * ny);
                float edge = .34f + .11f * (float)Math.cos(3 * a);
                if (glyphRadius < edge && glyphRadius > .12f) d = .8f * (1f - glyphRadius * .35f);
                break;
            default: // Möbius-inspired twisted loop silhouette with depth variation
                float angle = (float)Math.atan2(ny, nx);
                float mobiusRadius = (float)Math.sqrt(nx * nx + ny * ny);
                float band = mobiusRadius - (.43f + .055f * (float)Math.cos(angle * .5f));
                if (Math.abs(band) < .105f) {
                    d = .35f + .65f * (1f - Math.abs(band) / .105f) * (.5f + .5f * (float)Math.sin(angle * 1.5f));
                }
                break;
        }
        if (!symbols.isEmpty()) {
            int columns = 48;
            int cellW = Math.max(1, w / columns);
            int cellH = Math.max(1, h / 32);
            int cell = (y / cellH) * columns + (x / cellW);
            char trit = symbols.charAt(cell % symbols.length());
            float dataDepth = trit == '0' ? 0.12f : trit == '1' ? 0.48f : 0.88f;
            d = Math.max(d * 0.58f, dataDepth * 0.42f);
        }
        return Math.max(0f, Math.min(1f, d));
    }

    private int find(int[] p, int x) {
        while (p[x] != x) { p[x] = p[p[x]]; x = p[x]; }
        return x;
    }

    private TextView label(String s, int size, int color, boolean bold) {
        TextView t = new TextView(this);
        t.setText(s); t.setTextSize(size); t.setTextColor(color);
        if (bold) t.setTypeface(null, 1);
        t.setPadding(0, dp(5), 0, dp(5));
        return t;
    }

    private Button button(String s) {
        Button b = new Button(this); b.setText(s); b.setTextColor(Color.WHITE);
        b.setBackgroundTintList(android.content.res.ColorStateList.valueOf(0xFF254D78));
        return b;
    }
    private int dp(int v) { return (int)(v * getResources().getDisplayMetrics().density + .5f); }
}
