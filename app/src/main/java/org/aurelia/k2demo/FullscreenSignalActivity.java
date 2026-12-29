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

        Button magicEye = button("OPEN AURÉLIA MAGIC EYE CHAMBER");
        root.addView(magicEye);
        magicEye.setOnClickListener(v -> startActivity(new android.content.Intent(this, MagicEyeActivity.class)));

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
        geometry.setText("Enable 3D holographic depth illusion");
        geometry.setTextColor(Color.WHITE);
        geometry.setChecked(true);
        root.addView(geometry);
        geometry.setOnCheckedChangeListener((b, checked) -> {
            geometryEnabled = checked;
            geometryView.setEnabledPatterns(checked);
        });

        CheckBox motion = new CheckBox(this);
        motion.setText("Animate rotation and depth");
        motion.setTextColor(Color.WHITE);
        motion.setChecked(true);
        root.addView(motion);
        motion.setOnCheckedChangeListener((b, checked) -> geometryView.setMotionEnabled(checked));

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

    /** Pseudo-3D perspective tunnel and rotating wireframe polyhedra. */
    private static final class GeometryView extends View {
        private final Paint paint = new Paint(Paint.ANTI_ALIAS_FLAG);
        private int trit = 0;
        private int symbolIndex = 0;
        private float transition = 1f;
        private float phase = 0f;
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
                    double a=Math.toRadians(k*60 + phase*18 + symbolIndex*7);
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
                float rot=phase*.55f+n*.8f+symbolIndex*.035f;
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
