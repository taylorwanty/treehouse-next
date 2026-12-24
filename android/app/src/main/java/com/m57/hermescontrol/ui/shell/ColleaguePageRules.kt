package com.m57.hermescontrol.ui.shell

import kotlinx.serialization.Serializable

// Draft, not compiled. The colleague page (Dec 24 prototype, "mate:<id>").
// Work side only. Names come from the one-time firm list and Taylor's own
// notes to Punch. A colleague's company shows its one headline only: big
// changes, never routine news (portfolio_news.py).

internal const val COLLEAGUE_PAGE_SCHEMA = "treehouse-colleague-page-v1"

@Serializable
data class ColleagueCompany(val id: String, val name: String, val headline: String = "")

@Serializable
data class ColleagueInvestor(val id: String, val name: String, val about: String = "", val source: String, val asOf: String? = null)

@Serializable
data class ColleaguePageResponse(
    val schema: String,
    val id: String,
    val name: String,
    val office: String = "",
    val companies: List<ColleagueCompany> = emptyList(),
    val knows: List<ColleagueInvestor> = emptyList(),
    val notes: List<String> = emptyList(),
)

internal data class ColleaguePageView(
    val id: String,
    val name: String,
    val first: String,
    val label: String,
    val companiesTitle: String,
    val companies: List<ColleagueCompany>,
    val knowsTitle: String,
    val knows: List<ColleagueInvestor>,
    val knowsEmpty: String?,
    val knowsHint: String,
    val notes: List<String>,
)

/**
 * The colleague page, or null when the reply cannot be shown. An investor the
 * colleague "knows" must say where that came from; one with no source is a
 * guess and the whole reply is refused rather than shown as fact.
 */
internal fun colleaguePageView(response: ColleaguePageResponse, colleagueId: String): ColleaguePageView? {
    if (response.schema != COLLEAGUE_PAGE_SCHEMA || response.id != colleagueId || response.name.isBlank()) return null
    if (response.companies.any { it.id.isBlank() || it.name.isBlank() }) return null
    if (response.knows.any { it.id.isBlank() || it.name.isBlank() || it.source.isBlank() }) return null
    if (response.companies.map { it.id }.toSet().size != response.companies.size) return null
    if (response.knows.map { it.id }.toSet().size != response.knows.size) return null
    val name = response.name.trim()
    val first = firstName(name)
    val office = response.office.trim()
    return ColleaguePageView(
        id = colleagueId,
        name = name,
        first = first,
        label = if (office.isEmpty()) "Colleague" else "Colleague · $office",
        companiesTitle = "$first’s companies",
        companies = response.companies,
        knowsTitle = "Investors $first knows",
        knows = response.knows,
        knowsEmpty = if (response.knows.isEmpty()) "None noted yet." else null,
        knowsHint = "Add more by telling Punch who $first knows.",
        notes = response.notes.map { it.trim() }.filter { it.isNotEmpty() },
    )
}

internal fun colleagueInvestorLine(investor: ColleagueInvestor): String =
    listOf(investor.about.trim(), investor.source.trim(), investor.asOf.orEmpty().trim()).filter { it.isNotEmpty() }.joinToString(" · ")
