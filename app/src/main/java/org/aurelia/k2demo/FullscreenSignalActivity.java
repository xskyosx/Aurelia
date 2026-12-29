package org.aurelia.k2demo;

import android.app.Activity;
import android.animation.ArgbEvaluator;
import android.animation.ValueAnimator;
import android.graphics.Canvas;
import android.graphics.Color;
import android.graphics.Paint;
import android.graphics.Path;
import android.media.AudioFormat;
import android.media.AudioManager;
import android.media.AudioTrack;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.view.Gravity;
import android.view.View;
import android.view.WindowManager;
import android.widget.Button;
import android.widget.CheckBox;
import android.widget.EditText;
import android.widget.FrameLayout;
import android.widget.LinearLayout;
import android.widget.TextView;
import android.widget.Toast;
import java.util.Locale;
import java.util.Random;

public class FullscreenSignalActivity extends Activity {
    private final Handler handler = new Handler(Looper.getMainLooper());
    private String symbols = "";
    private int index = 0;
    private boolean running = false;
    private boolean audioEnabled = false;
    private boolean geometryEnabled = true;
    private TextView canvas, counter, note;
    private GeometryView geometryView;
    private AudioTrack track;
    private ValueAnimator animator;
    private static final int[] COLORS = {0xFF101827, 0xFF526985, 0xFFB7CDE5};
    private static final int[] TONES = {440, 554, 659};
    private static final int VISUAL_SLOT_MS = 950; // gradual transitions; intentionally not a strobe

    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        getWindow().getDecorView().setSystemUiVisibility(
            View.SYSTEM_UI_FLAG_FULLSCREEN | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION |
            View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY);
        symbols = getIntent().getStringExtra("symbols");
        if (symbols == null) symbols = "";
        buildUi();
    }

    private void buildUi() {
        LinearLayout root = new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        root.setGravity(Gravity.CENTER_HORIZONTAL);
        root.setPadding(28, 24, 28, 24);
        root.setBackgroundColor(0xFF080D16);

        TextView title = label("K2 / 013  •  GEOMETRIC SIGNAL LAB", 19, Color.WHITE, true);
        root.addView(title);

        FrameLayout visualStage = new FrameLayout(this);
        geometryView = new GeometryView(this);
        visualStage.addView(geometryView, new FrameLayout.LayoutParams(-1, -1));
        canvas = label("READY", 30, Color.WHITE, true);
        canvas.setGravity(Gravity.CENTER);
        visualStage.addView(canvas, new FrameLayout.LayoutParams(-1, -1));
        LinearLayout.LayoutParams cp = new LinearLayout.LayoutParams(-1, 0, 1f);
        cp.topMargin = 16; cp.bottomMargin = 16;
        root.addView(visualStage, cp);

        counter = label("0 / " + symbols.length() + " symbols", 15, 0xFFB9C8DA, false);
        root.addView(counter);
        CheckBox geometry = new CheckBox(this);
        geometry.setText("Show randomized geometric patterns");
        geometry.setTextColor(Color.WHITE);
        geometry.setChecked(true);
        root.addView(geometry);
        geometry.setOnCheckedChangeListener((b, checked) -> {
            geometryEnabled = checked;
            geometryView.setEnabledPatterns(checked);
        });

        CheckBox audio = new CheckBox(this);
        audio.setText("Enable quiet symbol tones");
        audio.setTextColor(Color.WHITE);
        audio.setChecked(false);
        root.addView(audio);
        audio.setOnCheckedChangeListener((b, checked) -> audioEnabled = checked);

        Button start = button("PLAY GEOMETRIC SIGNAL");
        root.addView(start);
        start.setOnClickListener(v -> startSignal());
        Button stop = button("STOP");
        root.addView(stop);
        stop.setOnClickListener(v -> stopSignal());

        TextView freqTitle = label("FREQUENCY EXPLORER  •  20 Hz–20,000 Hz", 14, 0xFF9BBCE8, true);
        root.addView(freqTitle);
        EditText hz = new EditText(this);
        hz.setSingleLine(true);
        hz.setInputType(android.text.InputType.TYPE_CLASS_NUMBER);
        hz.setText("440");
        hz.setTextColor(Color.WHITE);
        hz.setHintTextColor(0xFF8794A8);
        hz.setHint("Frequency in Hz");
        hz.setBackgroundColor(0xFF1B2638);
        root.addView(hz, new LinearLayout.LayoutParams(-1, 54));
        Button test = button("TEST SELECTED FREQUENCY");
        root.addView(test);
        test.setOnClickListener(v -> {
            String raw = hz.getText().toString().trim();
            try {
                int f = Integer.parseInt(raw);
                if (f < 20 || f > 20000) throw new IllegalArgumentException("Enter a value from 20 to 20,000 Hz.");
                if (f < 80 || f > 8000) {
                    note.setText(f + " Hz recorded as a simulated/out-of-practical-speaker-range value. No tone emitted.");
                } else {
                    playTone(f, 220);
                    note.setText("Playing " + f + " Hz briefly at low amplitude. Actual speaker response varies by device.");
                }
            } catch (Exception e) {
                Toast.makeText(this, e.getMessage() == null ? "Enter a valid frequency." : e.getMessage(), Toast.LENGTH_LONG).show();
            }
        });

        note = label("Patterns are decorative data visualizations, not mind-programming. Values outside 80–8,000 Hz are display-only.", 12, 0xFF8794A8, false);
        root.addView(note);
        setContentView(root);
    }

    private void startSignal() {
        if (symbols.isEmpty()) {
            note.setText("No encoded symbols received. Return to the main screen and encode text first.");
            return;
        }
        stopSignal();
        running = true;
        index = 0;
        tick();
    }

    private void tick() {
        if (!running || index >= symbols.length()) {
            stopSignal();
            counter.setText("Signal complete • " + symbols.length() + " symbols");
            return;
        }
        char symbol = symbols.charAt(index);
        int trit = symbol == '0' ? 0 : symbol == '1' ? 1 : 2;
        canvas.setText("SYMBOL  " + symbol);
        counter.setText(String.format(Locale.US, "%d / %d  •  %d ms smooth pattern transition", index + 1, symbols.length(), VISUAL_SLOT_MS));
        geometryView.setPattern(trit, index);
        if (animator != null) animator.cancel();
        animator = ValueAnimator.ofFloat(0f, 1f);
        animator.setDuration(VISUAL_SLOT_MS);
        animator.addUpdateListener(a -> geometryView.setTransition((Float) a.getAnimatedValue()));
        animator.start();
        if (audioEnabled) playTone(TONES[trit], 110);
        index++;
        handler.postDelayed(this::tick, VISUAL_SLOT_MS + 100);
    }

    private void playTone(int frequency, int durationMs) {
        releaseTrack();
        final int sampleRate = 24000;
        int count = Math.max(1, sampleRate * durationMs / 1000);
        short[] samples = new short[count];
        for (int i = 0; i < count; i++) {
            double edge = Math.min(1.0, Math.min(i / 240.0, (count - i) / 360.0));
            samples[i] = (short)(Math.sin(2.0 * Math.PI * frequency * i / sampleRate) * 700 * Math.max(0, edge));
        }
        try {
            track = new AudioTrack(AudioManager.STREAM_MUSIC, sampleRate, AudioFormat.CHANNEL_OUT_MONO,
                AudioFormat.ENCODING_PCM_16BIT, count * 2, AudioTrack.MODE_STATIC);
            track.write(samples, 0, samples.length);
            track.play();
            AudioTrack current = track;
            handler.postDelayed(() -> { if (track == current) releaseTrack(); }, durationMs + 80);
        } catch (Exception e) { releaseTrack(); note.setText("Audio unavailable on this device; visual signal remains usable."); }
    }

    private void releaseTrack() {
        if (track != null) {
            try { track.pause(); track.flush(); track.stop(); } catch (Exception ignored) {}
            try { track.release(); } catch (Exception ignored) {}
            track = null;
        }
    }

    private void stopSignal() {
        running = false;
        handler.removeCallbacksAndMessages(null);
        if (animator != null) { animator.cancel(); animator = null; }
        releaseTrack();
        if (canvas != null) canvas.setText("SIGNAL STOPPED");
        if (geometryView != null) geometryView.reset();
    }

    private TextView label(String value, int size, int color, boolean bold) {
        TextView t = new TextView(this);
        t.setText(value); t.setTextSize(size); t.setTextColor(color);
        if (bold) t.setTypeface(null, 1);
        t.setPadding(0, 8, 0, 8);
        return t;
    }
    private Button button(String value) {
        Button b = new Button(this); b.setText(value); b.setTextColor(Color.WHITE);
        b.setBackgroundTintList(android.content.res.ColorStateList.valueOf(0xFF304A69));
        LinearLayout.LayoutParams p = new LinearLayout.LayoutParams(-1, 50);
        p.topMargin = 5; p.bottomMargin = 5; b.setLayoutParams(p); return b;
    }
    @Override protected void onDestroy() {
        stopSignal();
        getWindow().clearFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        super.onDestroy();
    }

    /** Seeded per symbol so the same K2 stream produces reproducible geometry. */
    private static final class GeometryView extends View {
        private final Paint paint = new Paint(Paint.ANTI_ALIAS_FLAG);
        private int trit = 0;
        private int symbolIndex = 0;
        private float transition = 1f;
        private boolean enabledPatterns = true;
        private final int[] palette = {
            0xFF101827, 0xFF172A3F, 0xFF244B62, 0xFF397C83,
            0xFF8DAA91, 0xFFC4B58A, 0xFFB77B68, 0xFF806A9E
        };

        GeometryView(Activity context) {
            super(context);
            setLayerType(View.LAYER_TYPE_SOFTWARE, null);
        }

        void setPattern(int nextTrit, int nextIndex) {
            trit = nextTrit;
            symbolIndex = nextIndex;
            transition = 0f;
            invalidate();
        }
        void setTransition(float value) { transition = value; invalidate(); }
        void setEnabledPatterns(boolean enabled) { enabledPatterns = enabled; invalidate(); }
        void reset() { transition = 1f; symbolIndex = 0; trit = 0; invalidate(); }

        @Override protected void onDraw(Canvas canvas) {
            super.onDraw(canvas);
            int base = palette[trit % palette.length];
            canvas.drawColor(base);
            if (!enabledPatterns) return;
            float alpha = Math.max(0.12f, Math.min(1f, transition));
            Random random = new Random(0x0135A7L + symbolIndex * 7919L + trit * 104729L);
            float w = getWidth(), h = getHeight();
            float cx = w * 0.5f, cy = h * 0.5f;
            float unit = Math.min(w, h);
            int count = 12 + trit * 4;
            for (int i = 0; i < count; i++) {
                float radius = unit * (0.08f + random.nextFloat() * 0.38f);
                float x = cx + (random.nextFloat() - 0.5f) * w * 0.72f;
                float y = cy + (random.nextFloat() - 0.5f) * h * 0.72f;
                int color = palette[(i + symbolIndex + trit + 1) % palette.length];
                paint.setColor(color);
                paint.setAlpha((int)(alpha * (45 + random.nextInt(100))));
                paint.setStyle((i % 3 == 0) ? Paint.Style.FILL : Paint.Style.STROKE);
                paint.setStrokeWidth(Math.max(1.5f, unit * 0.004f));
                paint.setStrokeJoin(Paint.Join.ROUND);
                int shape = random.nextInt(5);
                if (shape == 0) {
                    canvas.drawCircle(x, y, radius * 0.55f, paint);
                } else if (shape == 1) {
                    canvas.drawRect(x - radius * 0.55f, y - radius * 0.55f,
                        x + radius * 0.55f, y + radius * 0.55f, paint);
                } else {
                    int sides = shape == 2 ? 3 : shape == 3 ? 6 : 8;
                    Path path = polygon(x, y, radius * 0.72f, sides, random.nextFloat() * 360f);
                    canvas.drawPath(path, paint);
                }
            }
            paint.setStyle(Paint.Style.STROKE);
            paint.setStrokeWidth(Math.max(2f, unit * 0.006f));
            paint.setColor(0x99FFFFFF);
            paint.setAlpha((int)(90 * alpha));
            for (int ring = 1; ring <= 3; ring++) {
                canvas.drawCircle(cx, cy, unit * (0.10f + ring * 0.105f), paint);
            }
        }

        private Path polygon(float cx, float cy, float radius, int sides, float rotation) {
            Path path = new Path();
            for (int i = 0; i < sides; i++) {
                double angle = Math.toRadians(rotation + i * 360.0 / sides);
                float x = cx + (float)Math.cos(angle) * radius;
                float y = cy + (float)Math.sin(angle) * radius;
                if (i == 0) path.moveTo(x, y); else path.lineTo(x, y);
            }
            path.close();
            return path;
        }
    }
}
