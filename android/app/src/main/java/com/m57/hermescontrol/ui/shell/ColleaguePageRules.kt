package com.m57.hermescontrol.ui.shell

import kotlinx.serialization.Serializable
import java.time.LocalDate

// Draft, not compiled. The colleague page (Dec 24 prototype, "mate:<id>").
// Work side only. It reads the reply of colleague_page() in colleagues.py.
// "Knows" means a relationship on record: every entry carries its source and
// date. Sharing an investor is not knowing them.

@Serializable
data class ColleagueCompany(val id: String, val name: String, val source: String, val asOf: String)

@Serializable
data class ColleagueKnows(val investorId: String, val investor: String, val source: String, val asOf: String)

@Serializable
data class ColleagueNote(val id: String, val on: String, val text: String)

@Serializable
data class ColleaguePageResponse(
    val id: String,
    val name: String,
    val office: String = "",
    val label: String = "",
    val companies: List<ColleagueCompany> = emptyList(),
    val knows: List<ColleagueKnows> = emptyList(),
    val knowsNote: String? = null,
    val addMore: String = "",
    val notes: List<ColleagueNote> = emptyList(),
    val notesNote: String? = null,
)

internal data class ColleaguePageView(
    val id: String,
    val name: String,
    val first: String,
    val label: String,
    val companiesTitle: String,
    val companies: List<ColleagueCompany>,
    val knowsTitle: String,
    val knows: List<ColleagueKnows>,
    val knowsEmpty: String?,
    val addMore: String,
    val notes: List<ColleagueNote>,
    val notesEmpty: String?,
)

private fun colleagueDay(value: String): Boolean = runCatching { LocalDate.parse(value).toString() == value }.getOrDefault(false)

/**
 * The colleague page, or null when the reply cannot be shown. An investor the
 * colleague "knows" must say where that came from and when; one without is a
 * guess, and the whole reply is refused rather than shown as fact.
 */
internal fun colleaguePageView(response: ColleaguePageResponse, colleagueId: String): ColleaguePageView? {
    if (response.id != colleagueId || colleagueId.isBlank() || response.name.isBlank()) return null
    if (response.companies.any { it.id.isBlank() || it.name.isBlank() }) return null
    if (response.knows.any { it.investorId.isBlank() || it.investor.isBlank() || it.source.isBlank() || !colleagueDay(it.asOf) }) return null
    if (response.notes.any { it.text.isBlank() || !colleagueDay(it.on) }) return null
    if (response.companies.map { it.id }.toSet().size != response.companies.size) return null
    if (response.knows.map { it.investorId }.toSet().size != response.knows.size) return null
    val name = response.name.trim()
    val first = firstName(name)
    val office = response.office.trim()
    return ColleaguePageView(
        id = colleagueId,
        name = name,
        first = first,
        // The office is left empty when it is not known; it is never guessed.
        label = if (office.isEmpty()) "Colleague" else "Colleague · $office",
        companiesTitle = "$first’s companies",
        companies = response.companies,
        knowsTitle = "Investors $first knows",
        knows = response.knows,
        knowsEmpty = if (response.knows.isEmpty()) response.knowsNote?.trim()?.takeIf { it.isNotEmpty() } ?: "None noted yet." else null,
        addMore = response.addMore.trim().ifEmpty { "Add more by telling Punch." },
        notes = response.notes,
        notesEmpty = if (response.notes.isEmpty()) response.notesNote?.trim()?.takeIf { it.isNotEmpty() } ?: "No notes yet." else null,
    )
}

internal fun colleagueKnowsLine(knows: ColleagueKnows): String = "${knows.source.trim()} · ${knows.asOf}"
