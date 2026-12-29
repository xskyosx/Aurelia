package org.aurelia.k2demo;

import android.content.Context;
import android.graphics.Canvas;
import android.graphics.Color;
import android.graphics.Paint;
import android.graphics.Path;
import android.graphics.Typeface;
import android.view.View;

/** Shared, low-flash geometric visualizer for the AURÉLIA home screen and K2 lab. */
public final class KaleidoscopeView extends View {
    private final Paint paint = new Paint(Paint.ANTI_ALIAS_FLAG);
    private final int[][] palettes = {
        {0xFF101827, 0xFF526985, 0xFFB7CDE5, 0xFF6C8EAD},
        {0xFF17132B, 0xFF69558F, 0xFFC5A8E8, 0xFF8D78B8},
        {0xFF102522, 0xFF397F70, 0xFFB2E3C9, 0xFF5EAA91}
    };
    private int symbol = 0;
    private float progress = 0f;
    private String caption = "AURÉLIA • K2 / 013";
    private boolean showCaption = true;

    public KaleidoscopeView(Context context) { super(context); setLayerType(View.LAYER_TYPE_SOFTWARE, null); }
    public void setSymbol(int value) { symbol = Math.max(0, Math.min(2, value)); invalidate(); }
    public void setProgress(float value) { progress = Math.max(0f, Math.min(1f, value)); invalidate(); }
    public void setCaption(String value) { caption = value == null ? "" : value; invalidate(); }
    public void setShowCaption(boolean value) { showCaption = value; invalidate(); }

    @Override protected void onDraw(Canvas canvas) {
        super.onDraw(canvas);
        float w = getWidth(), h = getHeight();
        float cx = w / 2f, cy = h / 2f;
        float radius = Math.max(1f, Math.min(w, h) * 0.46f);
        int[] colors = palettes[symbol];
        canvas.drawColor(colors[0]);
        canvas.save();
        canvas.translate(cx, cy);
        canvas.rotate(progress * 18f);
        for (int ring = 0; ring < 4; ring++) {
            float outer = radius * (1f - ring * 0.205f);
            float inner = outer * 0.60f;
            for (int sector = 0; sector < 12; sector++) {
                canvas.save();
                canvas.rotate(sector * 30f + ring * 7.5f);
                paint.setStyle(Paint.Style.FILL);
                paint.setColor(colors[(sector + ring) % colors.length]);
                Path shard = new Path();
                shard.moveTo(0, -inner);
                shard.lineTo(outer * 0.34f, -outer * 0.86f);
                shard.lineTo(outer * 0.22f, -inner * 0.42f);
                shard.lineTo(0, -inner * 0.18f);
                shard.close();
                canvas.drawPath(shard, paint);
                paint.setStyle(Paint.Style.STROKE);
                paint.setStrokeWidth(Math.max(1f, radius * 0.005f));
                paint.setColor(0x99FFFFFF);
                Path edge = new Path();
                edge.moveTo(0, -inner);
                edge.lineTo(outer * 0.34f, -outer * 0.86f);
                edge.lineTo(0, -inner * 0.18f);
                canvas.drawPath(edge, paint);
                canvas.restore();
            }
        }
        paint.setStyle(Paint.Style.FILL);
        paint.setColor(colors[2]);
        canvas.drawCircle(0, 0, radius * 0.105f, paint);
        paint.setStyle(Paint.Style.STROKE);
        paint.setStrokeWidth(Math.max(2f, radius * 0.012f));
        paint.setColor(0xDDFFFFFF);
        canvas.drawCircle(0, 0, radius * 0.105f, paint);
        canvas.restore();
        if (showCaption && !caption.isEmpty()) {
            paint.setStyle(Paint.Style.FILL);
            paint.setTypeface(Typeface.create(Typeface.DEFAULT, Typeface.BOLD));
            paint.setTextAlign(Paint.Align.CENTER);
            paint.setTextSize(Math.max(13f, Math.min(24f, w * 0.055f)));
            paint.setColor(Color.WHITE);
            canvas.drawText(caption, cx, cy + radius * 0.72f, paint);
        }
    }
}
