package br.scriptlab;

import android.app.Activity;
import android.content.*;
import android.net.Uri;
import android.os.*;
import android.provider.MediaStore;
import android.util.Base64;
import android.view.*;
import android.webkit.*;
import android.widget.FrameLayout;
import java.io.*;
import java.util.*;

/** Mostra a página do Script Lab, que mora dentro do aplicativo. Não usa internet: só abre arquivos de assets. */
public class Tela extends Activity {
    static final String CASA = "https://appassets.androidplatform.net/";
    static final int SALVAR = 7;
    WebView w;
    FrameLayout caixa;
    int quedas;

    @Override protected void onCreate(Bundle b) {
        super.onCreate(b);
        caixa = new FrameLayout(this);
        caixa.setBackgroundColor(0xFF12382F);
        caixa.setOnApplyWindowInsetsListener((v, i) -> {      // não deixa a página ficar embaixo da câmera, das barras nem do teclado
            if (Build.VERSION.SDK_INT >= 30) {
                android.graphics.Insets s = i.getInsets(WindowInsets.Type.systemBars() | WindowInsets.Type.displayCutout() | WindowInsets.Type.ime());
                v.setPadding(s.left, s.top, s.right, s.bottom);
                return WindowInsets.CONSUMED;
            }
            v.setPadding(i.getSystemWindowInsetLeft(), i.getSystemWindowInsetTop(), i.getSystemWindowInsetRight(), i.getSystemWindowInsetBottom());
            return i.consumeSystemWindowInsets();
        });
        setContentView(caixa);
        abre();
    }

    void abre() {
        w = new WebView(this);
        w.setBackgroundColor(0xFF12382F);
        WebSettings s = w.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setAllowFileAccess(false);
        s.setAllowContentAccess(false);
        s.setMediaPlaybackRequiresUserGesture(false);
        w.addJavascriptInterface(new Ponte(), "Lab");
        w.setWebViewClient(new WebViewClient() {
            @Override public WebResourceResponse shouldInterceptRequest(WebView v, WebResourceRequest r) {
                Uri u = r.getUrl();
                if (!u.toString().startsWith(CASA)) return null;
                String a = u.getPath().substring(1);
                try {
                    return new WebResourceResponse(tipo(a), a.matches(".*\\.(html|js|json|txt)") ? "utf-8" : null, getAssets().open(a));
                } catch (IOException e) {
                    return new WebResourceResponse("text/plain", "utf-8", 404, "Not Found", new HashMap<>(), new ByteArrayInputStream(new byte[0]));
                }
            }
            @Override public boolean shouldOverrideUrlLoading(WebView v, WebResourceRequest r) {   // link de fora abre no navegador
                if (r.getUrl().toString().startsWith(CASA)) return false;
                try { startActivity(new Intent(Intent.ACTION_VIEW, r.getUrl())); } catch (ActivityNotFoundException e) { }
                return true;
            }
            @Override public boolean onRenderProcessGone(WebView v, RenderProcessGoneDetail d) {   // faltou memória: abre de novo em vez de fechar
                caixa.removeAllViews();
                v.destroy();
                if (++quedas > 3) { finish(); return true; }
                abre();
                android.widget.Toast.makeText(Tela.this, "Faltou memória no celular. Tenta uma música mais curta.", android.widget.Toast.LENGTH_LONG).show();
                return true;
            }
        });
        caixa.addView(w, new FrameLayout.LayoutParams(-1, -1));
        w.loadUrl(CASA + "index.html");
    }

    static String tipo(String a) {
        String f = a.substring(a.lastIndexOf('.') + 1);
        switch (f) {
            case "html": return "text/html";
            case "js": return "text/javascript";
            case "json": return "application/json";
            case "opus": return "audio/ogg";
            case "woff2": return "font/woff2";
            case "webp": return "image/webp";
            default: return "text/plain";
        }
    }

    @Override protected void onPause() { super.onPause(); if (w != null) w.evaluateJavascript("window.sair&&sair()", null); }

    void avisa(String r) { runOnUiThread(() -> w.evaluateJavascript("window.salvou&&salvou('" + r + "')", null)); }

    File guardado() { return new File(getCacheDir(), "audio.mp3"); }

    void copia(Uri u) throws IOException {
        try (InputStream e = new FileInputStream(guardado()); OutputStream s = getContentResolver().openOutputStream(u)) {
            byte[] b = new byte[65536];
            for (int n; (n = e.read(b)) > 0; ) s.write(b, 0, n);
        }
    }

    @Override protected void onActivityResult(int q, int r, Intent d) {
        if (q != SALVAR) return;
        if (r != RESULT_OK || d == null || d.getData() == null) { avisa("declined"); return; }
        try { copia(d.getData()); avisa("ok"); } catch (Exception e) { avisa("erro"); }
    }

    class Ponte {
        OutputStream f;

        @JavascriptInterface public void copiar(String t) {
            runOnUiThread(() -> ((ClipboardManager) getSystemService(CLIPBOARD_SERVICE)).setPrimaryClip(ClipData.newPlainText("Script Lab", t)));
        }

        @JavascriptInterface public String colar() {
            java.util.concurrent.FutureTask<String> t = new java.util.concurrent.FutureTask<>(() -> {
                ClipData c = ((ClipboardManager) getSystemService(CLIPBOARD_SERVICE)).getPrimaryClip();
                return c == null || c.getItemCount() == 0 ? "" : String.valueOf(c.getItemAt(0).coerceToText(Tela.this));
            });
            runOnUiThread(t);
            try { return t.get(); } catch (Exception e) { return ""; }
        }

        @JavascriptInterface public void comeca() { try { f = new FileOutputStream(guardado()); } catch (IOException e) { f = null; } }

        @JavascriptInterface public void pedaco(String b) {
            try { if (f != null) f.write(Base64.decode(b, Base64.DEFAULT)); } catch (IOException e) { fecha(); }
        }

        void fecha() { try { if (f != null) f.close(); } catch (IOException e) { } f = null; }

        @JavascriptInterface public void salva(String nome) {
            if (f == null) { avisa("erro"); return; }
            fecha();
            if (Build.VERSION.SDK_INT < 29) { pergunta(nome); return; }
            Uri u = null;
            try {
                ContentValues v = new ContentValues();
                v.put(MediaStore.MediaColumns.DISPLAY_NAME, nome);
                v.put(MediaStore.MediaColumns.MIME_TYPE, "audio/mpeg");
                v.put(MediaStore.MediaColumns.IS_PENDING, 1);
                u = getContentResolver().insert(MediaStore.Downloads.EXTERNAL_CONTENT_URI, v);
                copia(u);
                v.clear();
                v.put(MediaStore.MediaColumns.IS_PENDING, 0);
                getContentResolver().update(u, v, null, null);
                avisa("ok");
            } catch (Exception e) {
                android.util.Log.w("ScriptLab", "nao salvou em Downloads", e);
                try { if (u != null) getContentResolver().delete(u, null, null); } catch (Exception x) { }
                pergunta(nome);
            }
        }

        /** celular antigo, ou que recusou a pasta Downloads: a pessoa escolhe onde guardar */
        void pergunta(String nome) {
            Intent i = new Intent(Intent.ACTION_CREATE_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE).setType("audio/mpeg").putExtra(Intent.EXTRA_TITLE, nome);
            runOnUiThread(() -> { try { startActivityForResult(i, SALVAR); } catch (ActivityNotFoundException e) { avisa("erro"); } });
        }
    }
}
