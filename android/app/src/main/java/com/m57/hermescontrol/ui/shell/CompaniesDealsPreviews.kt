package com.m57.hermescontrol.ui.shell

import androidx.compose.runtime.Composable
import androidx.compose.ui.tooling.preview.Preview

// Draft, not compiled. Previews of the companies and deals screens with the
// made-up data of design/prototype.html, one for each reference picture, so
// Punch can hold Android Studio's preview beside design/screens/.
// Every name and number here is invented. Nothing is read, and every tap does nothing.
// Dates are written the way the replies carry them (2026-06-03), which is the one
// place a preview's words differ from the picture ("Last contact Jun 3").

private const val PHONE = 412 // the width the reference pictures were taken at

private fun deal(id: String, name: String, stage: DealStage, about: String, next: String, since: String) =
    PipelineDeal(id, name, stage.wire, "active", about, next, since)

private val previewDeals = listOf(
    deal("vela", "Vela Thermal", DealStage.DILIGENCE_LIST_SENT, "Heat pumps for factories · Torrance",
        "Waiting for them to open the data room", "You sent the list yesterday"),
    deal("orbit", "Orbit Loom", DealStage.DATA_ROOM_REVIEW, "Industrial textiles · Los Angeles",
        "Finish reviewing the data room", "Opened 3 days ago"),
    deal("pico", "Picoflow", DealStage.TERM_SHEET_OUT, "Lab pumps · San Diego", "Term sheet is with their board", "Sent 6 days ago"),
    deal("kloan", "Kestrel Optics, growth loan", DealStage.INTRO_CALL, "Existing client · new request",
        "Hold the intro call on the new loan", "Nina asked on Dec 18"),
    deal("ridge", "Ridgeline Storage", DealStage.UNDERWRITING_AND_LOAN_DOCS, "Grid batteries · Oakland",
        "Send comments on the loan documents", "Due Tue, Dec 29"),
)

private val previewPipeline = PipelineResponse(PIPELINE_SCHEMA, previewDeals)

private val previewPortfolio = PortfolioResponse(
    PORTFOLIO_SCHEMA,
    listOf(
        PortfolioCompany("kestrel", "Kestrel Optics", "you", "Letter of credit: collect their signed form", "Started last week"),
        PortfolioCompany("nimbus", "Nimbus Farms", "you", "Quarterly call is 3 weeks late", "Last call Sep 2"),
        PortfolioCompany("marlow", "Marlow Systems", "team", "In the news: cut a fifth of its staff", "Dana Whitfield · Boston",
            "Dana Whitfield", "dana", "Boston office"),
        PortfolioCompany("cinder", "Cascade Aerospace", "team", "Nothing big this week", "Raj Mehta · Seattle",
            "Raj Mehta", "raj", "Seattle office"),
        PortfolioCompany("tern", "Tern Logistics", "done", "All caught up", "Last call Dec 10"),
    ),
)

private val previewPaths = listOf(
    IntroPath("own_contact", true, "Tidewater Ventures", "lead", "Devon Clarke", null, "Your records", "2026-09-12"),
    IntroPath("colleague_knows", true, "Tidewater Ventures", "lead", "Dana Whitfield", null, "Your note", "2026-10-01"),
    IntroPath("own_contact", true, "Longshore Capital", "participant", "Maya Ortiz", null, "Your records", "2026-06-03"),
)

private val previewHarbor = FundedCompanyPage(
    id = "harbor",
    name = "Harbor Robotics",
    placeLine = "El Segundo · Robotics",
    about = "Robots that inspect port cranes and ship hulls.",
    prospect = ProspectMark.ADDED_BY_PUNCH,
    inPipeline = false,
    paths = previewPaths,
    round = "$18M Series A",
    announced = "Announced today",
    roundSource = "Term sheet newsletter, today",
    investors = listOf(RoundInvestor("tide", "Tidewater Ventures", true), RoundInvestor("long", "Longshore Capital", false)),
    logged = emptyList(),
    known = listOf("Punch first noted them in October, when they opened a second test site.", "No meeting or message on record."),
    recordsAsOf = "Dec 16",
    news = listOf(
        StoryLink("n1", "Harbor Robotics raises $18M Series A for port inspection", "Term sheet newsletter"),
        StoryLink("n5", "Navy opens $40M call for autonomous inspection", "Defense newsletter"),
    ),
)

private val previewKestrel = ClientPage(
    id = "kestrel",
    name = "Kestrel Optics",
    about = "Client since 2025",
    yourMove = true,
    headline = "Letter of credit: collect their signed form",
    since = "Started last week",
    openItems = listOf(ClientOpenItem("kloan", "Kestrel Optics, growth loan", DealStage.INTRO_CALL, "Hold the intro call on the new loan")),
    contact = "Nina Cole, CFO",
    lastCall = "Last call Nov 18",
    nextCall = "Next quarterly call by Feb 18",
    investorNote = "You spoke to Maya there on Jun 3. Due now.",
    investor = DealLink("long", "Longshore Capital"),
    news = listOf(StoryLink("n7", "Kestrel Optics wins a $12M Air Force contract", "Google News alert")),
    touched = listOf("New supplier needs the letter of credit before shipping.", "Ask how the second product launch went."),
)

private val previewMarlow = ColleagueCompanyPage(
    id = "marlow",
    name = "Marlow Systems",
    about = "Client since 2024 · Boston",
    managerId = "dana",
    manager = "Dana Whitfield",
    office = "Boston office",
    news = listOf(StoryLink("n9", "Marlow Systems cuts a fifth of its staff", "Google News alert")),
    investor = DealLink("tide", "Tidewater Ventures"),
)

private val previewDana = ColleaguePageResponse(
    id = "dana",
    name = "Dana Whitfield",
    office = "Boston office",
    companies = listOf(ColleagueCompany("marlow", "Marlow Systems", "Firm portfolio list", "2026-12-16")),
    knows = listOf(ColleagueKnows("tide", "Tidewater Ventures", "Your note", "2026-10-01")),
    addMore = "Add more by telling Punch, such as “Dana knows the partners at Longshore.”",
    notes = listOf(ColleagueNote("note-1", "2026-10-01", "Told you in October that she knows the Tidewater partners well.")),
)

private val previewTidewater = InvestorPage(
    id = "tide",
    name = "Tidewater Ventures",
    about = "Early-stage hardware and robotics.",
    lately = "Three hardware deals since October.",
    contacts = listOf(InvestorContact("devon", "Devon Clarke", "Last contact Sep 12")),
    holdings = listOf(
        InvestorHolding("marlow", "Marlow Systems", "Dana Whitfield", "Boston office"),
        InvestorHolding("tern", "Tern Logistics", null, null),
    ),
    colleagues = listOf(InvestorColleague("dana", "Dana Whitfield", "Boston office")),
    deals = listOf(InvestorDeal("harbor", "Harbor Robotics", "$18M Series A")),
)

private val previewKeel = InvestorPage(
    id = "keel",
    name = "Keel Seed Fund",
    about = "First checks into manufacturing.",
    lately = "New to your records.",
    contacts = emptyList(),
    holdings = listOf(
        InvestorHolding("nimbus", "Nimbus Farms", null, null),
        InvestorHolding("cinder", "Cascade Aerospace", "Raj Mehta", "Seattle office"),
    ),
    colleagues = emptyList(),
    deals = listOf(InvestorDeal("lattice", "Lattice Forge", "$6M seed")),
)

private val previewFundings = listOf(
    FundingRow("harbor", "Harbor Robotics", "$18M Series A", "Tidewater Ventures", ProspectMark.ADDED_BY_PUNCH, "today", true),
    FundingRow("lattice", "Lattice Forge", "$6M seed", "Keel Seed Fund", ProspectMark.ADDED_BY_PUNCH, "today", true),
    FundingRow("f1", "Cobalt Grid", "$25M Series B · Boston · Energy", "", ProspectMark.NOT_A_PROSPECT, "", false),
    FundingRow("f2", "Northline Fund II", "$120M new fund · New York · Investor", "", ProspectMark.NOT_A_PROSPECT, "", false),
    FundingRow("f3", "Paperplane AI", "$210M Series E · San Francisco · Software", "", ProspectMark.NOT_A_PROSPECT, "", false),
)

private fun dealPage(id: String, contact: String, investor: DealLink, client: DealLink?, touched: String) =
    DealPageResponse(DEAL_PAGE_SCHEMA, previewDeals.first { it.id == id }, contact, investor, client, listOf(touched))

// design/screens/07-funded-company-best-way-in.png
@Preview(name = "07 Funded company, best way in", widthDp = PHONE)
@Composable
private fun FundedCompanyPreview() {
    FundedCompanyContent(previewHarbor, {}, {}, {}, {}, {}, {}, {}, {}, {}, {}, {}, {})
}

@Preview(name = "07 Funded company, not in Prospects, no way in", widthDp = PHONE)
@Composable
private fun FundedCompanyBarePreview() {
    val bare = previewHarbor.copy(prospect = ProspectMark.NOT_A_PROSPECT, inPipeline = true, paths = emptyList(), logged = listOf("Met the founder at a dinner."))
    FundedCompanyContent(bare, {}, {}, {}, {}, {}, {}, {}, {}, {}, {}, {}, {})
}

// design/screens/09-client-with-two-open-items.png
@Preview(name = "09 Client with two open items", widthDp = PHONE)
@Composable
private fun ClientPagePreview() {
    ClientPageContent(previewKestrel, {}, {}, {}, {}, {}, {})
}

// design/screens/10-deal-page.png
@Preview(name = "10 Deal page, your move", widthDp = PHONE)
@Composable
private fun DealPagePreview() {
    val page = dealPage("kloan", "Nina Cole, CFO", DealLink("long", "Longshore Capital"), DealLink("kestrel", "Kestrel Optics"),
        "Nina raised it at the end of the Nov 18 call.")
    DealPageContent(page, {}, {}, { _, _ -> }, { _, _ -> }, {}, {}, {})
}

@Preview(name = "10 Deal page, waiting on them", widthDp = PHONE)
@Composable
private fun DealPageWaitingPreview() {
    val page = dealPage("pico", "Leo Grant, CFO", DealLink("keel", "Keel Seed Fund"), null, "They asked about a longer draw period.")
    DealPageContent(page, {}, {}, { _, _ -> }, { _, _ -> }, {}, {}, {})
}

// design/screens/25-pipeline.png
@Preview(name = "25 Pipeline", widthDp = PHONE)
@Composable
private fun PipelinePreview() {
    PipelinePortfolioContent(previewPipeline, previewPortfolio, "Today", {}, {}, {}, {})
}

// design/screens/26-portfolio.png
@Preview(name = "26 Portfolio", widthDp = PHONE)
@Composable
private fun PortfolioPreview() {
    PipelinePortfolioContent(previewPipeline, previewPortfolio, "Today", {}, {}, {}, {}, startOnPortfolio = true)
}

// design/screens/27-colleague-company.png
@Preview(name = "27 Colleague company", widthDp = PHONE)
@Composable
private fun ColleagueCompanyPreview() {
    ColleagueCompanyContent(previewMarlow, {}, {}, {}, {})
}

// design/screens/28-colleague-page.png
@Preview(name = "28 Colleague page", widthDp = PHONE)
@Composable
private fun ColleaguePagePreview() {
    ColleaguePageContent(previewDana, "dana", {}, {}, {}, {}, {})
}

// design/screens/29-investor-page.png
@Preview(name = "29 Investor page", widthDp = PHONE)
@Composable
private fun InvestorPagePreview() {
    InvestorPageContent(previewTidewater, {}, {}, {}, {}, {}, {})
}

@Preview(name = "29 Investor page, no one known there", widthDp = PHONE)
@Composable
private fun InvestorPageEmptyPreview() {
    InvestorPageContent(previewKeel, {}, {}, {}, {}, {}, {})
}

// design/screens/30-prospects.png
@Preview(name = "30 Prospects", widthDp = PHONE)
@Composable
private fun ProspectsPreview() {
    ProspectsContent(previewFundings, "Today", {}, {}, {})
}

@Preview(name = "30 Prospects, all fundings", widthDp = PHONE)
@Composable
private fun AllFundingsPreview() {
    ProspectsContent(previewFundings, "Today", {}, {}, {}, startOnAllFundings = true)
}
