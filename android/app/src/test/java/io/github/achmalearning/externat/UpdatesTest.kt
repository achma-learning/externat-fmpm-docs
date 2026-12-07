package io.github.achmalearning.externat

import io.github.achmalearning.externat.data.AvailableUpdate
import io.github.achmalearning.externat.data.GithubRelease
import io.github.achmalearning.externat.data.ReleaseAsset
import io.github.achmalearning.externat.data.Updates
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

/** Logique de mise à jour, sans réseau : comparaison de versions, lecture de l'API, rythme hebdomadaire. */
class UpdatesTest {
    private val apk = ReleaseAsset("externat-fmpm-1.1.0.apk", "https://example.org/a.apk", 9_437_184)
    private val zip = ReleaseAsset("externat-fmpm-1.1.0.zip", "https://example.org/a.zip", 9_000_000)

    @Test
    fun versionsCompareNumericallyAndPreReleasesComeFirst() {
        assertTrue(Updates.compareVersions("1.10.0", "1.9.2") > 0)
        assertTrue(Updates.compareVersions("v1.0.1", "1.0.0") > 0)
        assertEquals(0, Updates.compareVersions("1.0", "1.0.0"))
        assertTrue(Updates.compareVersions("1.1.0", "1.1.0-beta.2") > 0)
        assertTrue(Updates.compareVersions("1.1.0-beta.10", "1.1.0-beta.2") > 0)
        assertTrue(Updates.compareVersions("1.1.0-beta.1", "1.0.9") > 0)
        assertTrue(Updates.compareVersions("1.0.0", "1.0.12") < 0)
    }

    @Test
    fun parsesGithubResponseIgnoringUnknownFields() {
        val release = Updates.parse(
            """
            {"url":"x","tag_name":"v1.1.0","html_url":"https://github.com/r","draft":false,"prerelease":false,
             "author":{"login":"a"},"assets":[{"name":"externat-fmpm-1.1.0.apk","size":9437184,
             "browser_download_url":"https://example.org/a.apk","content_type":"application/vnd.android.package-archive"}]}
            """.trimIndent(),
        )
        assertEquals("v1.1.0", release.tag)
        assertEquals(AvailableUpdate("1.1.0", "https://example.org/a.apk", 9_437_184), Updates.availableUpdate(release, "1.0.0"))
    }

    @Test
    fun onlyNewerPublishedReleasesWithAnApkAreOffered() {
        val release = GithubRelease("v1.1.0", assets = listOf(zip, apk))
        assertEquals("https://example.org/a.apk", Updates.availableUpdate(release, "1.0.0")?.apkUrl)
        assertNull(Updates.availableUpdate(release, "1.1.0"))
        assertNull(Updates.availableUpdate(release, "1.2.0"))
        assertNull(Updates.availableUpdate(release.copy(prerelease = true), "1.0.0"))
        assertNull(Updates.availableUpdate(release.copy(draft = true), "1.0.0"))
        assertNull(Updates.availableUpdate(release.copy(assets = listOf(zip)), "1.0.0"))
    }

    @Test
    fun automaticCheckRunsAtMostWeekly() {
        val day = 24L * 60 * 60 * 1000
        val now = 100 * day
        assertTrue(Updates.isCheckDue(0, now))
        assertFalse(Updates.isCheckDue(now - 6 * day, now))
        assertTrue(Updates.isCheckDue(now - 7 * day, now))
        assertTrue(Updates.isCheckDue(now + day, now)) // horloge revenue en arrière
    }

    @Test
    fun refusedVersionIsNotProposedAgainAutomatically() {
        val update = AvailableUpdate("1.1.0", "u", 0)
        assertTrue(Updates.shouldPrompt(update, manual = false, dismissedVersion = null))
        assertFalse(Updates.shouldPrompt(update, manual = false, dismissedVersion = "1.1.0"))
        assertTrue(Updates.shouldPrompt(update, manual = false, dismissedVersion = "1.0.5"))
        assertTrue(Updates.shouldPrompt(update, manual = true, dismissedVersion = "1.1.0"))
    }
}
