package io.github.achmalearning.externat.data

import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import kotlinx.serialization.SerialName
import kotlinx.serialization.Serializable
import kotlinx.serialization.json.Json
import java.io.IOException
import java.net.HttpURLConnection
import java.net.URL

/** Sous-ensemble de la réponse de l'API GitHub « dernière release ». */
@Serializable
data class GithubRelease(
    @SerialName("tag_name") val tag: String,
    @SerialName("html_url") val pageUrl: String = "",
    val draft: Boolean = false,
    val prerelease: Boolean = false,
    val assets: List<ReleaseAsset> = emptyList(),
)

@Serializable
data class ReleaseAsset(
    val name: String,
    @SerialName("browser_download_url") val url: String,
    val size: Long = 0,
)

/** Une version plus récente que celle installée, avec son APK. */
data class AvailableUpdate(val version: String, val apkUrl: String, val sizeBytes: Long)

/**
 * Mises à jour : la seule connexion de l'app. Une requête GET vers l'API GitHub des releases du dépôt
 * (aucune donnée envoyée), au démarrage si la dernière vérification date d'une semaine, ou à la demande.
 * L'APK se télécharge ensuite dans le navigateur : pas de permission d'installation dans l'app.
 */
object Updates {
    const val LATEST_RELEASE_URL = "https://api.github.com/repos/achma-learning/externat-fmpm-docs/releases/latest"
    const val CHECK_INTERVAL_MS = 7L * 24 * 60 * 60 * 1000

    private val json = Json { ignoreUnknownKeys = true }

    fun parse(body: String): GithubRelease = json.decodeFromString(body)

    /** Vérification automatique due : jamais faite, plus d'une semaine, ou horloge revenue en arrière. */
    fun isCheckDue(lastCheck: Long, now: Long): Boolean =
        lastCheck <= 0 || now - lastCheck >= CHECK_INTERVAL_MS || now < lastCheck

    /** La release si elle est plus récente que [installed] et contient un APK ; sinon `null`. */
    fun availableUpdate(release: GithubRelease, installed: String): AvailableUpdate? {
        if (release.draft || release.prerelease) return null
        val version = release.tag.removePrefix("v")
        if (compareVersions(version, installed) <= 0) return null
        val apk = release.assets.firstOrNull { it.name.endsWith(".apk", ignoreCase = true) } ?: return null
        return AvailableUpdate(version, apk.url, apk.size)
    }

    /** Proposer la mise à jour : toujours après une recherche manuelle ; sinon, pas une version déjà refusée. */
    fun shouldPrompt(update: AvailableUpdate, manual: Boolean, dismissedVersion: String?): Boolean =
        manual || update.version != dismissedVersion

    /** Comparaison SemVer simplifiée : « 1.10.0 » > « 1.9.2 », « 1.1.0 » > « 1.1.0-beta.2 ». */
    fun compareVersions(a: String, b: String): Int {
        val (coreA, preA) = split(a)
        val (coreB, preB) = split(b)
        for (i in 0 until maxOf(coreA.size, coreB.size)) {
            val c = coreA.getOrElse(i) { 0 }.compareTo(coreB.getOrElse(i) { 0 })
            if (c != 0) return c
        }
        return when {
            preA == null && preB == null -> 0
            preA == null -> 1
            preB == null -> -1
            else -> comparePreRelease(preA, preB)
        }
    }

    private fun split(v: String): Pair<List<Int>, String?> {
        val clean = v.trim().removePrefix("v").substringBefore('+')
        val core = clean.substringBefore('-').split('.').map { it.toIntOrNull() ?: 0 }
        return core to clean.substringAfter('-', "").ifEmpty { null }
    }

    private fun comparePreRelease(a: String, b: String): Int {
        val pa = a.split('.')
        val pb = b.split('.')
        for (i in 0 until minOf(pa.size, pb.size)) {
            val na = pa[i].toIntOrNull()
            val nb = pb[i].toIntOrNull()
            val c = if (na != null && nb != null) na.compareTo(nb) else pa[i].compareTo(pb[i])
            if (c != 0) return c
        }
        return pa.size.compareTo(pb.size)
    }

    /** Télécharge la description de la dernière release (thread d'E/S). */
    suspend fun fetchLatest(appVersion: String, url: String = LATEST_RELEASE_URL): GithubRelease =
        withContext(Dispatchers.IO) {
            val connection = URL(url).openConnection() as HttpURLConnection
            try {
                connection.connectTimeout = 10_000
                connection.readTimeout = 10_000
                connection.setRequestProperty("Accept", "application/vnd.github+json")
                connection.setRequestProperty("User-Agent", "ExternatFMPM/$appVersion")
                val code = connection.responseCode
                if (code != HttpURLConnection.HTTP_OK) throw IOException("HTTP $code")
                parse(connection.inputStream.bufferedReader().use { it.readText() })
            } finally {
                connection.disconnect()
            }
        }
}
