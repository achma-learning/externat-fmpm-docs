package io.github.achmalearning.externat.ui

import android.app.Application
import androidx.lifecycle.AndroidViewModel
import androidx.lifecycle.viewModelScope
import io.github.achmalearning.externat.BuildConfig
import io.github.achmalearning.externat.data.AvailableUpdate
import io.github.achmalearning.externat.data.Catalog
import io.github.achmalearning.externat.data.ContentRepository
import io.github.achmalearning.externat.data.Objectif
import io.github.achmalearning.externat.data.PdfFiles
import io.github.achmalearning.externat.data.ThemeMode
import io.github.achmalearning.externat.data.UserPreferences
import io.github.achmalearning.externat.data.UserState
import io.github.achmalearning.externat.data.Updates
import io.github.achmalearning.externat.data.VersionFilter
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.SharingStarted
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.flow.stateIn
import kotlinx.coroutines.launch

/** Demande d'ouverture d'une spécialité (depuis les favoris, l'historique ou la recherche). */
data class OpenRequest(val dossier: String, val entryKey: String?, val showPdf: Boolean = false, val id: Long = System.nanoTime())

/** État de la recherche de mise à jour, affiché dans les paramètres. */
sealed interface UpdateState {
    data object Idle : UpdateState
    data object Checking : UpdateState
    data object UpToDate : UpdateState
    data class Available(val update: AvailableUpdate) : UpdateState
    data object Failed : UpdateState
}

sealed interface CatalogState {
    data object Loading : CatalogState
    data class Ready(val catalog: Catalog) : CatalogState
    data class Error(val message: String) : CatalogState
}

class AppViewModel(application: Application) : AndroidViewModel(application) {
    private val prefs = UserPreferences(application)

    private val _catalog = MutableStateFlow<CatalogState>(CatalogState.Loading)
    val catalog: StateFlow<CatalogState> = _catalog.asStateFlow()

    /** `null` tant que DataStore n'a pas été lu (évite d'afficher des filtres par défaut une fraction de seconde). */
    val user: StateFlow<UserState?> = prefs.state.stateIn(viewModelScope, SharingStarted.Eagerly, null)

    private val _openRequest = MutableStateFlow<OpenRequest?>(null)
    val openRequest: StateFlow<OpenRequest?> = _openRequest.asStateFlow()

    private val _update = MutableStateFlow<UpdateState>(UpdateState.Idle)
    val update: StateFlow<UpdateState> = _update.asStateFlow()

    /** Mise à jour à proposer (boîte de dialogue Accepter / Plus tard), `null` sinon. */
    private val _updatePrompt = MutableStateFlow<AvailableUpdate?>(null)
    val updatePrompt: StateFlow<AvailableUpdate?> = _updatePrompt.asStateFlow()

    init {
        viewModelScope.launch {
            _catalog.value = runCatching { CatalogState.Ready(ContentRepository(application).load()) }
                .getOrElse { CatalogState.Error(it.message ?: it.toString()) }
        }
        viewModelScope.launch { PdfFiles.cleanupOldVersions(application) }
        // Recherche automatique : builds release seulement (les tests Robolectric tournent en debug, sans réseau).
        if (BuildConfig.AUTO_UPDATE_CHECK) {
            viewModelScope.launch {
                val state = prefs.state.first()
                if (state.autoUpdateCheck && Updates.isCheckDue(state.lastUpdateCheck, System.currentTimeMillis())) {
                    checkForUpdate(manual = false)
                }
            }
        }
    }

    /** Interroge GitHub ; [manual] = bouton des paramètres (affiche l'état et repropose une version refusée). */
    fun checkForUpdate(manual: Boolean = true) {
        if (_update.value == UpdateState.Checking) return
        viewModelScope.launch {
            if (manual) _update.value = UpdateState.Checking
            val result = runCatching { Updates.fetchLatest(BuildConfig.VERSION_NAME) }
            val release = result.getOrNull()
            if (release == null) {
                // Hors ligne : silencieux au démarrage (nouvel essai au prochain lancement).
                _update.value = if (manual) UpdateState.Failed else UpdateState.Idle
                return@launch
            }
            prefs.setLastUpdateCheck(System.currentTimeMillis())
            val available = Updates.availableUpdate(release, BuildConfig.VERSION_NAME)
            _update.value = if (available == null) UpdateState.UpToDate else UpdateState.Available(available)
            val dismissed = prefs.state.first().dismissedUpdate
            if (available != null && Updates.shouldPrompt(available, manual, dismissed)) _updatePrompt.value = available
        }
    }

    /** « Mettre à jour » : l'écran ouvre le téléchargement ; on ferme seulement la boîte de dialogue. */
    fun acceptUpdate() {
        _updatePrompt.value = null
    }

    /** « Plus tard » : la recherche automatique ne reproposera pas cette version. */
    fun dismissUpdate(update: AvailableUpdate) {
        _updatePrompt.value = null
        launch { prefs.setDismissedUpdate(update.version) }
    }

    fun requestOpen(dossier: String, entryKey: String?, showPdf: Boolean = false) {
        _openRequest.value = OpenRequest(dossier, entryKey, showPdf)
    }

    fun consumeOpenRequest(request: OpenRequest) {
        if (_openRequest.value?.id == request.id) _openRequest.value = null
    }

    fun setChecked(objectif: Objectif, checked: Boolean) = launch { prefs.setChecked(objectif.id, checked) }
    fun uncheckAll(objectifs: List<Objectif>) = launch { prefs.uncheckAll(objectifs.map { it.id }) }
    fun toggleFavorite(key: String) = launch { prefs.toggleFavorite(key) }
    fun addRecent(key: String) = launch { prefs.addRecent(key) }
    fun clearRecents() = launch { prefs.clearRecents() }
    fun setFilters(year: Int?, version: VersionFilter) = launch { prefs.setFilters(year, version) }
    fun setThemeMode(mode: ThemeMode) = launch { prefs.setThemeMode(mode) }
    fun setDynamicColor(enabled: Boolean) = launch { prefs.setDynamicColor(enabled) }
    fun setDarkPages(enabled: Boolean) = launch { prefs.setDarkPages(enabled) }
    fun setAutoUpdateCheck(enabled: Boolean) = launch { prefs.setAutoUpdateCheck(enabled) }

    private fun launch(block: suspend () -> Unit) {
        viewModelScope.launch { block() }
    }
}
