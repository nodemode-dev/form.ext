package ai.nodemode.formext

import android.content.Context
import android.net.Uri
import android.provider.OpenableColumns
import org.json.JSONArray
import org.json.JSONObject
import java.io.File
import java.io.FileInputStream
import java.io.FileOutputStream

object Files {
    private const val NAME_MAX = 120
    private val unsafe = Regex("[^A-Za-z0-9 ._()-]")

    fun home(context: Context): File = File(context.filesDir, "Formext").canonicalFile.apply { mkdirs() }

    fun inside(context: Context, path: String): File? {
        val file = runCatching { File(path).canonicalFile }.getOrNull() ?: return null
        val root = home(context)
        return file.takeIf { it.isFile && it.path.startsWith(root.path + File.separator) }
    }

    fun displayName(context: Context, uri: Uri): String? = runCatching {
        context.contentResolver.query(uri, arrayOf(OpenableColumns.DISPLAY_NAME), null, null, null)?.use { cursor ->
            if (cursor.moveToFirst()) cursor.getString(0) else null
        }
    }.getOrNull() ?: uri.lastPathSegment?.substringAfterLast('/')

    fun bringIn(context: Context, uri: Uri): File? = runCatching {
        val given = displayName(context, uri)?.let { unsafe.replace(it, "_").trim('.', ' ') }.orEmpty()
        val stem = given.ifEmpty { "Extension.formpkg" }.take(NAME_MAX)
        val name = if (stem.lowercase().endsWith(".formpkg")) stem else "${stem.substringBeforeLast('.')}.formpkg"
        val inbox = File(home(context), "Inbox").apply { mkdirs() }
        var target = File(inbox, name)
        var n = 2
        while (target.exists()) target = File(inbox, "${name.removeSuffix(".formpkg")} ($n).formpkg").also { n++ }
        context.contentResolver.openInputStream(uri)?.use { input -> FileOutputStream(target).use { input.copyTo(it) } }
            ?: return null
        target
    }.getOrNull()

    fun copyOut(context: Context, file: File, uri: Uri): Boolean = runCatching {
        context.contentResolver.openOutputStream(uri, "wt")?.use { out -> FileInputStream(file).use { it.copyTo(out) } } != null
    }.getOrDefault(false)
}

object FormApps {
    val PACKAGES = linkedMapOf(
        "formvis" to "ai.nodemode.formvis",
        "formcut" to "app.formcut.desktop",
        "formwav" to "ai.nodemode.formwav",
        "formpdf" to "ai.nodemode.formpdf",
        "formdeck" to "ai.nodemode.formdeck",
        "formlit" to "ai.nodemode.formlit",
        "formmd" to "ai.nodemode.formmd",
        "formencoder" to "dev.formai.formencoder",
        "formvfx" to "ai.nodemode.formvfx",
        "formmcp" to "ai.nodemode.formmcp",
        "formtray" to "ai.nodemode.formtray",
        "formskills" to "ai.nodemode.formskills",
        "formportal" to "studio.formai.portal",
    )

    fun found(context: Context): JSONArray {
        val out = JSONArray()
        for ((product, pkg) in PACKAGES) {
            if (!EngineProvider.installed(context, pkg)) continue
            val version = runCatching { context.packageManager.getPackageInfo(pkg, 0).versionName }.getOrNull().orEmpty()
            val engine = EngineProvider.query(context, pkg)
            out.put(JSONObject().put("product", product).put("package", pkg).put("version", version)
                .put("engine", engine != null && engine.address.isNotEmpty())
                .put("same_signer", EngineProvider.sameSigner(context, pkg)))
        }
        return out
    }

    fun record(context: Context) {
        val target = File(Files.home(context), "android-apps.json")
        val part = File(target.path + ".part")
        part.writeText(JSONObject().put("format", "formext-android-apps").put("apps", found(context)).toString(2))
        part.renameTo(target)
    }

    fun open(context: Context, product: String): Boolean {
        val pkg = PACKAGES[product] ?: return false
        val launch = context.packageManager.getLaunchIntentForPackage(pkg) ?: return false
        return runCatching { context.startActivity(launch) }.isSuccess
    }
}
