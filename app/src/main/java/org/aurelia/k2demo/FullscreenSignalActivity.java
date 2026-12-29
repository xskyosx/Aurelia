package org.aurelia.k2demo;

import android.app.Activity;
import android.graphics.Color;
import android.animation.ArgbEvaluator;
import android.animation.ValueAnimator;
import android.media.AudioFormat;
import android.media.AudioManager;
import android.media.AudioTrack;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.os.SystemClock;
import android.view.Gravity;
import android.graphics.Canvas;
import android.graphics.Paint;
import android.graphics.Path;
import android.view.View;
import android.view.WindowManager;
import android.widget.Button;
import android.widget.CheckBox;
import android.widget.EditText;
import android.widget.LinearLayout;
import android.widget.FrameLayout;
import android.widget.GridLayout;
import android.widget.ScrollView;
import android.widget.TextView;
import android.widget.Toast;
import java.util.Locale;

public class FullscreenSignalActivity extends Activity {
    private final Handler handler = new Handler(Looper.getMainLooper());
    private String symbols = "";
    private int index = 0;
    private boolean running = false;
    private boolean audioEnabled = false;
    private KaleidoscopeView canvas;
    private GeometryView geometryView;
    private TextView counter, note, observatory, formulaReadout, keyboardReadout;
    private EditText lightRateInput, soundRateInput, xInput, yInput;
    private static final int PROCESS_TICK_MS = 5;
    private long tickCounter = 0;
    private long nextSymbolAt = 0;
    private long lastUiRefreshAt = 0;
    private double formulaInfluence = 0.0;
    private int lightSlotMs = 1000;
    private int soundIntervalMs = 1200;
    private long lastToneAt = 0;
    private AudioTrack track;
    private ValueAnimator animator;
    private static final int[] COLORS = {0xFF101827, 0xFF526985, 0xFFB7CDE5};
    // Independent channel rates; visual transitions remain gradual, never strobing.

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

        TextView title = label("K2 / 013  •  FULL-SCREEN LAB", 19, Color.WHITE, true);
        root.addView(title);

        Button magicEye = button("OPEN AURÉLIA MAGIC EYE CHAMBER");
        root.addView(magicEye);
        magicEye.setOnClickListener(v -> {
            android.content.Intent intent = new android.content.Intent(this, MagicEyeActivity.class);
            intent.putExtra("symbols", symbols);
            startActivity(intent);
        });

        FrameLayout visualStage = new FrameLayout(this);
        canvas = new KaleidoscopeView(this);
        canvas.setCaption("READY");
        canvas.setSymbol(0);
        geometryView = new GeometryView(this);
        geometryView.setVisibility(View.GONE);
        visualStage.addView(canvas, new FrameLayout.LayoutParams(-1, -1));
        visualStage.addView(geometryView, new FrameLayout.LayoutParams(-1, -1));
        LinearLayout.LayoutParams cp = new LinearLayout.LayoutParams(-1, 420);
        cp.topMargin = 16; cp.bottomMargin = 16;
        root.addView(visualStage, cp);

        Button viewMode = button("SHOW 3D DEPTH VIEW");
        root.addView(viewMode);
        viewMode.setOnClickListener(v -> {
            boolean show3d = geometryView.getVisibility() != View.VISIBLE;
            canvas.setVisibility(show3d ? View.GONE : View.VISIBLE);
            geometryView.setVisibility(show3d ? View.VISIBLE : View.GONE);
            viewMode.setText(show3d ? "SHOW KALEIDOSCOPE VIEW" : "SHOW 3D DEPTH VIEW");
        });

        counter = label("0 / " + symbols.length() + " symbols", 15, 0xFFB9C8DA, false);
        root.addView(counter);
        observatory = label("013 OBSERVATORY  •  waiting for stream", 12, 0xFF62F5B0, false);
        root.addView(observatory);
        root.addView(label("5 ms PROCESS TICK  •  smooth display rendering  •  buffered gentle audio", 12, 0xFF9BBCE8, true));
        root.addView(label("ALPHANUMERIC WINDOW  •  0–9 / A–Z", 12, 0xFFB9C8DA, true));
        root.addView(label("Six-trit byte window • symbol class = byte mod 36 • 0–9 / A–Z • 20–20,000 Hz", 10, 0xFF8794A8, false));
        root.addView(label("GEOMETRIC TRANSFORM  •  3x² + 3xy − 3y", 12, 0xFFB9C8DA, true));
        LinearLayout coordinates = new LinearLayout(this);
        coordinates.setOrientation(LinearLayout.HORIZONTAL);
        xInput = new EditText(this); configureRateInput(xInput, "1"); xInput.setHint("x");
        yInput = new EditText(this); configureRateInput(yInput, "2"); yInput.setHint("y");
        int formulaInputType = android.text.InputType.TYPE_CLASS_NUMBER |
            android.text.InputType.TYPE_NUMBER_FLAG_DECIMAL |
            android.text.InputType.TYPE_NUMBER_FLAG_SIGNED;
        xInput.setInputType(formulaInputType);
        yInput.setInputType(formulaInputType);
        coordinates.addView(xInput, new LinearLayout.LayoutParams(0, 54, 1f));
        coordinates.addView(yInput, new LinearLayout.LayoutParams(0, 54, 1f));
        root.addView(coordinates);
        formulaReadout = label("f(x,y) = 3x² + 3xy − 3y", 11, 0xFFFFC857, false);
        root.addView(formulaReadout);
        root.addView(label("INDEPENDENT CHANNEL RATES", 14, 0xFF9BBCE8, true));

        root.addView(label("LIGHT RATE • milliseconds per smooth color transition (500–5000)", 12, 0xFFB9C8DA, false));
        lightRateInput = new EditText(this);
        configureRateInput(lightRateInput, "1000");
        root.addView(lightRateInput, new LinearLayout.LayoutParams(-1, 54));

        root.addView(label("SOUND RATE • milliseconds between tones (500–5000)", 12, 0xFFB9C8DA, false));
        soundRateInput = new EditText(this);
        configureRateInput(soundRateInput, "1200");
        root.addView(soundRateInput, new LinearLayout.LayoutParams(-1, 54));

        CheckBox audio = new CheckBox(this);
        audio.setText("Enable quiet symbol tones + keyboard preview");
        audio.setTextColor(Color.WHITE);
        audio.setChecked(false);
        root.addView(audio);
        audio.setOnCheckedChangeListener((b, checked) -> audioEnabled = checked);

        Button start = button("PLAY SMOOTH SIGNAL");
        root.addView(start);
        start.setOnClickListener(v -> startSignal());
        Button stop = button("STOP");
        root.addView(stop);
        stop.setOnClickListener(v -> stopSignal());

        TextView freqTitle = label("SYMBOL FREQUENCY EXPLORER  •  20 Hz–20,000 Hz", 14, 0xFF9BBCE8, true);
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

        note = label("All 36 symbols have exact 20–20,000 Hz mappings. Playback is limited to 80–8,000 Hz; lower/higher values remain visible as data only.", 12, 0xFF8794A8, false);
        root.addView(note);
        createSymbolKeyboard(root);
        ScrollView scroll = new ScrollView(this);
        scroll.setFillViewport(true);
        scroll.addView(root);
        setContentView(scroll);
    }

    /** Build a 6x6 audition keyboard for the complete 0-9/A-Z symbol alphabet. */
    private void createSymbolKeyboard(LinearLayout root) {
        root.addView(label("K2 ALPHANUMERIC TONE KEYBOARD", 15, 0xFF9BBCE8, true));
        root.addView(label("Tap any key to inspect its log-spaced frequency and geometric signature.", 11, 0xFF8794A8, false));
        keyboardReadout = label("SELECT A SYMBOL  •  audio preview is opt-in", 13, 0xFF62F5B0, true);
        root.addView(keyboardReadout);

        GridLayout grid = new GridLayout(this);
        grid.setColumnCount(6);
        grid.setRowCount(6);
        grid.setUseDefaultMargins(false);
        String alphabet = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ";
        for (int i = 0; i < alphabet.length(); i++) {
            final char symbol = alphabet.charAt(i);
            Button key = new Button(this);
            key.setText(Character.toString(symbol));
            key.setTextSize(15);
            key.setTextColor(Color.WHITE);
            key.setBackgroundTintList(android.content.res.ColorStateList.valueOf(
                new int[] {0xFF42E8FF, 0xFF8B7CFF, 0xFFFF65C8, 0xFF62F5B0, 0xFFFFC857, 0xFF7AA7FF}[i % 6]));
            GridLayout.LayoutParams params = new GridLayout.LayoutParams(
                GridLayout.spec(i / 6), GridLayout.spec(i % 6, 1f));
            params.width = 0;
            params.height = 48;
            params.setMargins(3, 3, 3, 3);
            grid.addView(key, params);
            key.setOnClickListener(v -> previewAlphabetSymbol(symbol));
        }
        root.addView(grid, new LinearLayout.LayoutParams(-1, -2));
    }

    /** Inspect a symbol and update the live geometry; audio remains explicitly opt-in. */
    private void previewAlphabetSymbol(char symbol) {
        String value = Character.toString(symbol);
        double hz = frequencyForSymbol(value);
        int ordinal = symbol >= '0' && symbol <= '9'
            ? symbol - '0' : 10 + symbol - 'A';
        int tritClass = ordinal % 3;
        double signature = formulaInfluence + (ordinal - 17.5) / 35.0;

        keyboardReadout.setText(String.format(Locale.US,
            "KEY %s  •  %.2f Hz  •  CLASS %d/3  •  GEO %.3f",
            value, hz, tritClass, signature));
        canvas.setCaption("KEY  " + value + "  •  " + String.format(Locale.US, "%.1f Hz", hz));
        canvas.setSymbol(tritClass);
        canvas.setProgress(1f);
        geometryView.setPattern(tritClass, ordinal);
        geometryView.setFormulaInfluence(signature);
        geometryView.setTransition(1f);

        if (!audioEnabled) {
            note.setText("Selected " + value + " = " + String.format(Locale.US, "%.2f", hz) +
                " Hz. Turn on “Enable quiet symbol tones + keyboard preview” to audition supported tones.");
        } else if (hz >= 80.0 && hz <= 8000.0) {
            playTone((int)Math.round(hz), 180);
            note.setText("Previewing " + value + " at " + String.format(Locale.US, "%.2f", hz) +
                " Hz, low amplitude. Device speaker response varies.");
        } else {
            note.setText(value + " maps to " + String.format(Locale.US, "%.2f", hz) +
                " Hz. Kept as a frequency identity; outside the conservative 80–8,000 Hz playback band.");
        }
    }

    private void configureRateInput(EditText field, String initial) {
        field.setSingleLine(true);
        field.setInputType(android.text.InputType.TYPE_CLASS_NUMBER);
        field.setText(initial);
        field.setTextColor(Color.WHITE);
        field.setHintTextColor(0xFF8794A8);
        field.setBackgroundColor(0xFF1B2638);
    }

    private int parseRate(EditText field, String label) {
        try {
            int value = Integer.parseInt(field.getText().toString().trim());
            if (value < 500 || value > 5000) throw new IllegalArgumentException(label + " must be 500–5000 ms.");
            return value;
        } catch (NumberFormatException e) {
            throw new IllegalArgumentException(label + " must be a whole number of milliseconds.");
        }
    }

    private void startSignal() {
        if (symbols.isEmpty()) {
            note.setText("No encoded symbols received. Return to the main screen and encode text first.");
            return;
        }
        try {
            lightSlotMs = parseRate(lightRateInput, "Light rate");
            soundIntervalMs = parseRate(soundRateInput, "Sound rate");
            updateFormula();
        } catch (IllegalArgumentException e) {
            Toast.makeText(this, e.getMessage(), Toast.LENGTH_LONG).show();
            return;
        }
        stopSignal();
        lastToneAt = 0;
        running = true;
        index = 0;
        tickCounter = 0;
        nextSymbolAt = SystemClock.uptimeMillis();
        lastUiRefreshAt = 0;
        tick();
    }

    /**
     * The 5 ms cadence is a logical processing clock only. It never drives 200 Hz
     * screen flashes or 200 Hz audio pulses; visuals are smoothly animated and
     * audio is emitted as a quiet, buffered event on symbol boundaries.
     */
    private void tick() {
        if (!running) return;
        long now = SystemClock.uptimeMillis();
        tickCounter++;

        if (now >= nextSymbolAt) {
            if (index >= symbols.length()) {
                stopSignal();
                counter.setText("Signal complete • " + symbols.length() + " symbols • " + tickCounter + " process ticks");
                observatory.setText("013 OBSERVATORY  •  stream complete");
                return;
            }
            char symbol = symbols.charAt(index);
            int trit = symbol == '0' ? 0 : symbol == '1' ? 1 : 2;
            canvas.setCaption("SYMBOL  " + symbol);
            canvas.setSymbol(trit);
            geometryView.setPattern(trit, index);
            geometryView.setFormulaInfluence(formulaInfluence);
            String window = symbols.substring(index, Math.min(index + 6, symbols.length()));
            String alpha = decodeAlphabetWindow(window);
            double mappedHz = frequencyForSymbol(alpha);
            observatory.setText(String.format(Locale.US,
                "013[%d] = %s  •  ALPHA %s  •  %.2f Hz  •  f=%.3f",
                index, window, alpha, mappedHz, formulaInfluence));
            if (animator != null) animator.cancel();
            animator = ValueAnimator.ofFloat(0f, 1f);
            animator.setDuration(lightSlotMs);
            animator.addUpdateListener(a -> {
                canvas.setProgress((Float)a.getAnimatedValue());
                geometryView.setTransition((Float)a.getAnimatedValue());
            });
            animator.start();

            if (audioEnabled && isMappedSymbol(alpha) &&
                (lastToneAt == 0 || now - lastToneAt >= soundIntervalMs)) {
                int toneHz = (int)Math.round(mappedHz);
                if (toneHz >= 80 && toneHz <= 8000) {
                    playTone(toneHz, 110);
                    lastToneAt = now;
                } else {
                    note.setText(String.format(Locale.US,
                        "%s maps to %.2f Hz. Frequency retained in the stream map; outside conservative phone-speaker playback band (80–8,000 Hz).",
                        alpha, mappedHz));
                }
            }
            index += 6;
            nextSymbolAt = now + lightSlotMs + 100;
        }

        if (now - lastUiRefreshAt >= 100) {
            counter.setText(String.format(Locale.US,
                "%d / %d symbols  •  5 ms tick #%d  •  light %d ms  •  audio interval %d ms",
                index, symbols.length(), tickCounter, lightSlotMs, soundIntervalMs));
            lastUiRefreshAt = now;
        }
        handler.postDelayed(this::tick, PROCESS_TICK_MS);
    }

    /** Decode one six-trit byte and map its display class to 0-9/A-Z; source bytes stay unchanged. */
    private String decodeAlphabetWindow(String window) {
        if (window.length() != 6) return "partial";
        int value = 0;
        for (int i = 0; i < window.length(); i++) {
            char c = window.charAt(i);
            int digit = c == '0' ? 0 : c == '1' ? 1 : c == '3' ? 2 : -1;
            if (digit < 0) return "invalid";
            value = value * 3 + digit;
        }
        if (value > 255) return "invalid:" + value;
        int symbolIndex = value % 36;
        if (symbolIndex < 10) return Character.toString((char)('0' + symbolIndex));
        return Character.toString((char)('A' + symbolIndex - 10));
    }

    private boolean isMappedSymbol(String symbol) {
        return symbol != null && symbol.length() == 1 &&
            ((symbol.charAt(0) >= '0' && symbol.charAt(0) <= '9') ||
             (symbol.charAt(0) >= 'A' && symbol.charAt(0) <= 'Z'));
    }

    /** Map 36 symbols evenly in log-frequency space, including exact 20 Hz and 20 kHz endpoints. */
    private double frequencyForSymbol(String symbol) {
        if (!isMappedSymbol(symbol)) return 0.0;
        char c = symbol.charAt(0);
        int ordinal = c >= '0' && c <= '9' ? c - '0' : 10 + c - 'A';
        return 20.0 * Math.pow(1000.0, ordinal / 35.0);
    }

    /** User expression 1*x*(x*3+y*3)+(0*3-y*3), simplified exactly. */
    private double evaluateGeometryFormula(double x, double y) {
        return 1.0 * x * (x * 3.0 + y * 3.0) + (0.0 * 3.0 - y * 3.0);
    }

    private void updateFormula() {
        try {
            double x = Double.parseDouble(xInput.getText().toString().trim());
            double y = Double.parseDouble(yInput.getText().toString().trim());
            formulaInfluence = evaluateGeometryFormula(x, y);
            if (!Double.isFinite(formulaInfluence)) throw new IllegalArgumentException("Non-finite result");
            formulaReadout.setText(String.format(Locale.US,
                "f(x,y) = 3x² + 3xy − 3y  •  x=%.3f  y=%.3f  →  %.3f",
                x, y, formulaInfluence));
        } catch (Exception e) {
            formulaReadout.setText("Enter finite numeric x and y values.");
            formulaInfluence = 0.0;
        }
    }

    private void playTone(int frequency, int durationMs) {
        releaseTrack();
        final int sampleRate = 24000;
        int count = Math.max(1, sampleRate * durationMs / 1000);
        short[] samples = new short[count];
        for (int i = 0; i < count; i++) {
            double edge = Math.min(1.0, Math.min(i / 240.0, (count - i) / 360.0));
            samples[i] = (short)(Math.sin(2.0 * Math.PI * frequency * i / sampleRate) * 900 * Math.max(0, edge));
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
        if (canvas != null) {
            canvas.setCaption("SIGNAL STOPPED");
            canvas.setSymbol(0);
            canvas.setProgress(0f);
            if (geometryView != null) geometryView.reset();
        }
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
    @Override protected void onDestroy() { stopSignal(); getWindow().clearFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON); super.onDestroy(); }

    /** Pseudo-3D perspective tunnel and rotating wireframe polyhedra. */
    private static final class GeometryView extends View {
        private final Paint paint = new Paint(Paint.ANTI_ALIAS_FLAG);
        private int trit = 0;
        private int symbolIndex = 0;
        private float transition = 1f;
        private float phase = 0f;
        private float formulaOffset = 0f;
        private boolean enabledPatterns = true;
        private boolean motionEnabled = true;
        private ValueAnimator motionAnimator;
        private final int[] palette = {
            0xFF42E8FF, 0xFF8B7CFF, 0xFFFF65C8, 0xFF62F5B0,
            0xFFFFC857, 0xFF7AA7FF, 0xFFFF8066, 0xFFE6F3FF
        };
        private static final int[][] EDGES = {
            {0,1},{1,2},{2,3},{3,0},{4,5},{5,6},{6,7},{7,4},
            {0,4},{1,5},{2,6},{3,7}
        };

        GeometryView(Activity context) {
            super(context);
            setLayerType(View.LAYER_TYPE_SOFTWARE, null);
            motionAnimator = ValueAnimator.ofFloat(0f, (float)(Math.PI * 2));
            motionAnimator.setDuration(12000);
            motionAnimator.setRepeatCount(ValueAnimator.INFINITE);
            motionAnimator.addUpdateListener(a -> {
                phase = (Float)a.getAnimatedValue();
                invalidate();
            });
            if (motionEnabled) motionAnimator.start();
        }

        void setPattern(int nextTrit, int nextIndex) {
            trit = nextTrit; symbolIndex = nextIndex; transition = 0f; invalidate();
        }
        void setTransition(float value) { transition = value; invalidate(); }
        void setFormulaInfluence(double value) {
            double wrapped = Math.atan(value) / Math.PI;
            formulaOffset = (float)wrapped;
            invalidate();
        }
        void setEnabledPatterns(boolean enabled) { enabledPatterns = enabled; invalidate(); }
        void setMotionEnabled(boolean enabled) {
            motionEnabled = enabled;
            if (motionAnimator == null) return;
            if (enabled && motionAnimator.isStarted()) return;
            if (enabled) motionAnimator.start(); else motionAnimator.cancel();
        }
        void reset() { transition = 1f; symbolIndex = 0; trit = 0; invalidate(); }

        @Override protected void onAttachedToWindow() {
            super.onAttachedToWindow();
            if (motionEnabled && motionAnimator != null && !motionAnimator.isStarted()) motionAnimator.start();
        }
        @Override protected void onDetachedFromWindow() {
            if (motionAnimator != null) motionAnimator.cancel();
            super.onDetachedFromWindow();
        }

        @Override protected void onDraw(Canvas canvas) {
            super.onDraw(canvas);
            canvas.drawColor(0xFF050914);
            if (!enabledPatterns) return;
            float w=getWidth(), h=getHeight(), cx=w*.5f, cy=h*.5f;
            float unit=Math.min(w,h);
            float reveal=Math.max(.08f,Math.min(1f,transition));
            paint.setStyle(Paint.Style.STROKE);
            paint.setStrokeCap(Paint.Cap.ROUND);
            paint.setStrokeJoin(Paint.Join.ROUND);

            // Perspective tunnel: nested hexagonal portals shrink toward a vanishing point.
            int rings=13;
            for(int r=0;r<rings;r++){
                float z=(r+1f)/rings;
                float scale=.035f + z*.72f;
                float pulse=motionEnabled ? (float)Math.sin(phase*1.4f+r*.42f)*.012f : 0f;
                float radius=unit*(scale+pulse);
                paint.setColor(palette[(r+symbolIndex+trit)%palette.length]);
                paint.setAlpha((int)((25+175*z)*reveal));
                paint.setStrokeWidth(Math.max(1f,unit*(.0015f+z*.003f)));
                Path hex=new Path();
                for(int k=0;k<6;k++){
                    double a=Math.toRadians(k*60 + phase*18 + symbolIndex*7 + formulaOffset*90);
                    float x=cx+(float)Math.cos(a)*radius;
                    float y=cy+(float)Math.sin(a)*radius;
                    if(k==0)hex.moveTo(x,y);else hex.lineTo(x,y);
                }
                hex.close(); canvas.drawPath(hex,paint);
                if(r%2==0){
                    paint.setAlpha((int)(55*reveal));
                    canvas.drawLine(cx,cy,cx+radius,cy,paint);
                }
            }

            // Floating wireframe cubes with perspective projection and gentle rotation.
            int objects=3+trit;
            for(int n=0;n<objects;n++){
                float depth=.55f+n*.42f;
                float size=unit*(.11f+n*.045f);
                float ox=cx+(float)Math.sin(phase*.7f+n*2.1f)*unit*.13f;
                float oy=cy+(float)Math.cos(phase*.55f+n*1.7f)*unit*.12f;
                float rot=phase*.55f+n*.8f+symbolIndex*.035f+formulaOffset*.7f;
                float[][] vertices=new float[8][3];
                for(int v=0;v<8;v++){
                    vertices[v][0]=((v&1)==0?-1:1)*size;
                    vertices[v][1]=((v&2)==0?-1:1)*size;
                    vertices[v][2]=((v&4)==0?-1:1)*size;
                }
                float[][] projected=new float[8][2];
                for(int v=0;v<8;v++){
                    float x=vertices[v][0], y=vertices[v][1], z=vertices[v][2];
                    float x1=(float)(x*Math.cos(rot)-z*Math.sin(rot));
                    float z1=(float)(x*Math.sin(rot)+z*Math.cos(rot));
                    float y1=(float)(y*Math.cos(rot*.73f)-z1*Math.sin(rot*.73f));
                    float z2=(float)(y*Math.sin(rot*.73f)+z1*Math.cos(rot*.73f));
                    float perspective=3.4f/(3.4f+z2/size+depth);
                    projected[v][0]=ox+x1*perspective;
                    projected[v][1]=oy+y1*perspective;
                }
                paint.setColor(palette[(n+trit+symbolIndex)%palette.length]);
                paint.setAlpha((int)((95+n*35)*reveal));
                paint.setStrokeWidth(Math.max(2f,unit*.004f));
                for(int[] edge:EDGES){
                    canvas.drawLine(projected[edge[0]][0],projected[edge[0]][1],
                        projected[edge[1]][0],projected[edge[1]][1],paint);
                }
                paint.setStyle(Paint.Style.FILL);
                paint.setAlpha((int)(95*reveal));
                canvas.drawCircle(ox,oy,Math.max(2f,size*.035f),paint);
                paint.setStyle(Paint.Style.STROKE);
            }

            // Soft central glow, deliberately static in brightness (no flashing).
            paint.setStyle(Paint.Style.FILL);
            paint.setColor(palette[(trit+symbolIndex)%palette.length]);
            paint.setAlpha((int)(18*reveal));
            canvas.drawCircle(cx,cy,unit*.12f,paint);
        }
    }
}
