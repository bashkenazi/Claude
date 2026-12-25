# AlphaSense document types

Generated 2026-09-02 from `filingTypesV3` (live API call). **428 of 42,130 nodes** are listed, and that is the complete set you can filter on. Company Docs and Internal Content appear in full; News, Regulatory and Intellectual Property only to their first level. Those three branches do go two to three levels deeper in the live taxonomy — every individual publication, regulator and patent office is its own node, which is where the other 41,702 sit — but **AlphaSense rejects those deeper ids as filter values** with INVALID_VALUE (measured across every branch below the first level, 2026-09-02), so use the group id, which covers its whole subtree. The tool will still forward any numeric id you pass and report it under `filter.types.passed_through` — this list is what it can vouch for, not a restriction on what it will send. There is no direct API access from a claude.ai conversation.

## How to read this

- A **numeric id** in backticks (`15`, `12001`) is a filter value. Pass it in `document_types` on `alphasense_doc_search`; the tool accepts these ids but advertises only `broker_research`, `expert_calls` and `all`, so reach for an id only when those three cannot express the request. A parent id covers every descendant exactly, so `15` returns 10-K + 10-Q + 8-K and their transition/late-filing siblings; a list is OR.
- A **bold UPPER_CASE id** (`US_SEC_FILINGS`, `COMPANY_DOCS`) is a grouping label, not a filter value at the API. The tool accepts it anyway and expands it to the numeric ids shown after *expands to*.
- The number in parentheses after a name is how many direct sub-types it has in the full taxonomy.
- Never use `sources.ids` for any of these: on our account that filter ignores its input.

## Contents

- [Company Docs](#company-docs) — `COMPANY_DOCS`, 7 groups
  - [US Filings](#us-filings) — **US_SEC_FILINGS**
  - [Global Filings](#global-filings) — **GLOBAL_FILINGS**
  - [Companies House Filings](#companies-house-filings) — `20500`
  - [Press Releases](#press-releases) — `1030`
  - [Event Transcripts](#event-transcripts) — `12000`
  - [ESG](#esg) — `11000`
  - [Presentations & Other](#presentations--other) — `68`
- [News](#news) — `NEWS`, 5 groups
  - [Trade Publications](#trade-publications) — `20000`
  - [Thought Leadership](#thought-leadership) — `22000`
  - [Business News](#business-news) — `17000`
  - [Markets News](#markets-news) — `19000`
  - [General News](#general-news) — `18000`
- [Regulatory](#regulatory) — `REGULATORY`, 5 groups
  - [Macroeconomic](#macroeconomic) — `15000`
  - [Healthcare & Life Science](#healthcare--life-science) — `13000`
  - [Energy & Utilities](#energy--utilities) — `14000`
  - [Judicial](#judicial) — `16100`
  - [Other Regulatory & NGOs](#other-regulatory--ngos) — `16000`
- [Intellectual Property](#intellectual-property) — `Intellectual_Property`, 2 groups
  - [Patent News](#patent-news) — `24000`
  - [Patents](#patents) — `23000`
- [Internal Content](#internal-content) — `INTERNAL_CONTENT`, 16 groups
  - [Enterprise Sync](#enterprise-sync) — **ENTERPRISE_SYNC**
  - [Emailed In](#emailed-in) — `1061`
  - [Uploads](#uploads) — `1062`
  - [WebClipper](#webclipper) — `1067`
  - [Notebook](#notebook) — `1090`
  - [RSS Feeds](#rss-feeds) — `8000`
  - [Evernote](#evernote) — `1063`
  - [OneNote](#onenote) — `1064`
  - [SharePoint](#sharepoint) — `1065`
  - [FileSync](#filesync) — `1066`
  - [Box](#box) — `1068`
  - [Gong](#gong) — `1097`
  - [Google Drive](#google-drive) — `1099`
  - [Egnyte](#egnyte) — `1100`
  - [Notion](#notion) — `1103`
  - [AmazonS3](#amazons3) — `1104`

## Company Docs

Group id **COMPANY_DOCS** — expands to `15`, `23`, `28`, `30`, `46`, `55`, `1300`, `2100`, `500`, `1600`, `1700`, `1800` … +9 more.

### US Filings

**US_SEC_FILINGS** US Filings (12) — expands to `15`, `23`, `28`, `30`, `46`, `55`, `1300`, `2100`, `500`, `1600`, `1700`, `1800`

- `15` 10K / 10Q / 8K (7)
  - `16` 10K/10KA - Annual filings
  - `17` 10KT/10KTA - Transition reports annual
  - `18` 10Q/10QA - Quarterly filings
  - `19` 10QT/10QTA - Transition reports quarterly
  - `20` 8K/8KA - Event filings
  - `21` NT 10K/10KA - Notifications of late filing annual
  - `22` NT 10Q/10QA - Notifications of late filing quarterly
- `23` ADR Filings (43)
  - `109` 15F-12B/15F12BA - Notice of termination of a foreign private issuer's registration of a class of securities under Section 12(b).
  - `111` 15F-12D/15F12DA - Notice of termination of a foreign private issuer's registration of a class of securities under Section 12(d).
  - `110` 15F-12G/15F12GA - Notice of termination of a foreign private issuer's registration of a class of securities under Section 12(g).
  - `112` 15F-15D/15F15DA - Notice of a foreign private issuer's suspension of duty to file reports pursuant to Section 13 and 15(d)
  - `24` 20F/20FA - Annual filings
  - `113` 20FR12B/20FR12BA - Initial registration of a class of securities of foreign private issuers pursuant to section 12(b)
  - `114` 20FR12G/20FR12GA - Initial registration of a class of securities of foreign private issuers pursuant to section 12(b)
  - `25` 40F/40FA - Annual filings
  - `115` 40FR12B/40FR12BA - Registration of a class of securities of certain Canadian issuers pursuant to Section 12(b)
  - `116` 40FR12G/40FR12GA - Registration of a class of securities of certain Canadian issuers pursuant to Section 12(g)
  - `26` 6K/6KA - Event filings
  - `83` F-1/F-1A - Registration statement for securities of certain foreign private issuers
  - `101` F-10/F-10A - Registration statement for securities of certain Canadian issuers under the Securities Act of 1933
  - `102` F-10EF - Auto effective registration statement for securities of certain Canadian issuers under the Securities Act of 1933
  - `103` F-10POS - Post-effective amendment to a F-10EF registration
  - `84` F-1MEF - New registration statement filed under Rule 462(b) to add securities
  - `85` F-3/F-3A - Registration statement for specified transactions by certain foreign private issuers
  - `86` F-3ASR - Automatic shelf registration statement of securities of well-known seasoned issuers
  - `87` F-3D - Registration statement for dividend or interest reinvestment plan securities of foreign private issuers
  - `88` F-3DPOS - Post-Effective amendment to a F-3D registration
  - `89` F-3MEF - New registration statement filed under Rule 462(b) to add securities
  - `90` F-4/F-4A - Registration statement for securities issued by foreign private issuers in certain business combination transactions
  - `91` F-4EF - Auto effective registration statement for securities by certain foreign private issuers in connection with certain business combination transactions
  - `92` F-4MEF - New registration statement filed under Rule 462(b) to add securities to a prior related effective registration statement filed on Form F 4
  - `93` F-4POS - Post-effective amendment to a F-4EF registration
  - `94` F-6/F-6A - Registration statement for American Depositary Receipts representing securities of certain foreign private issuers
  - `95` F-6EF - Auto effective registration statement for American Depositary Receipts representing securities of certain foreign private issuers
  - `96` F-6POS - Post-effective amendment to a F-6EF registration
  - `97` F-7/F-7A - Registration statement for securities of certain Canadian issuers offered for cash upon the exercise of rights granted to existing security holders under the Securities Act of 1933
  - `98` F-7POS - Post-effective amendment to a F-7 registration
  - `99` F-8/F-8A - Registration statement for securities of certain Canadian issuers to be issued in exchange offers or a business combination under the Securities Act of 1933
  - `104` F-80/F-80A - Registration of securities of certain Canadian issuers to be issued in exchange offers or a business combination under the Securities Act of 1933
  - `105` F-80POS - Post-effective amendment to a F-80 registration
  - `100` F-8POS - Post-effective amendment to a F-8 registration
  - `106` F-9/F-9A - Registration of securities of certain investment grade debt or investment grade preferred securities of certain Canadian issuers under the Securities Act of 1933
  - `107` F-9EF - Auto effective registration of securities of certain investment grade debt or investment grade preferred securities of certain Canadian issuers under the Securities Act of 1933
  - `108` F-9POS - Post-effective amendment to a F-9EF registration
  - `27` NT20F - Notifications of late filing annual
  - `117` SC13E4F/SC13E4FA - Issuer tender offer statement filed pursuant to Rule 13(e)(4) by foreign issuers
  - `118` SC14D1F/SC14D1FA - Third party tender offer statement filed pursuant to Rule 14d-1(b) by foreign issuers
  - `119` SC14D9C - Written communication by the subject company relating to a third party tender offer
  - `120` SC14D9F/SC14D9FA - Solicitation/recommendation statement pursuant to Section 14(d)(4) and Rules 14d-1(b) and 14e-2(c) by foreign issuers
  - `121` SUPPL - Voluntary supplemental material filed pursuant to Section 11(a) by foreign issuers
- `28` SEC Correspondence (7)
  - `29` CORRESP - SEC correspondence letters (to SEC)
  - `301` CTORDER - Confidential Treatment Order
  - `300` DRSLTR - DRS Letter
  - `2051` SEC ACTION - SEC enforcement action
  - `2052` SEC STAFF ACTION - SEC staff accounting bulletin
  - `2053` SEC STAFF LETTER - SEC staff legal bulletin
  - `122` UPLOAD - SEC correspondence letters (from SEC)
- `30` Proxy Filings (16)
  - `31` DEF14A/DEFA14A/DEFR14A - Definitive proxy statements
  - `32` DEF14C/DEFA14C/DEFR14C - Definitive additional information
  - `33` DEFC14A - Definitive proxy - contested solicitations
  - `34` DEFC14C - Definitive information statement - contested solicitations
  - `35` DEFM14A - Definitive proxy statements - M&A
  - `36` DEFM14C - Definitive information statements - M&A
  - `37` DEFN14A/DFAN14A/DFRN14A - Definitive proxy - non management
  - `39` PRE14A/PRER14A - Preliminary proxy statements
  - `40` PRE14C/PRER14C - Preliminary information statements
  - `41` PREC14A - Preliminary proxy - contested solicitations
  - `42` PREC14C - Preliminary information statements - contested solicitations
  - `43` PREM14A - Preliminary proxy statements - M&A
  - `44` PREM14C - Preliminary information statements - M&A
  - `45` PREN14A/PRRN14A - Preliminary proxy statement filed by non-management
  - `140` PX14A6G - Notice of exempt solicitation
  - `141` PX14A6N - Notice of exempt solicitation in opposition to a proposed roll-up transaction filed pursuant to Rule 14a6(g)
- `46` Registration Statements (97)
  - `1939` 1-A - Offering statement
  - `1940` 1-A POS - Post-qualification amendment to offering statement
  - `1941` 1-A-W - Offering statement withdrawal
  - `1942` 1-E - Offering notification
  - `1944` 1-Z - Offering exit report
  - `1945` 1-Z-W - Offering exit report - withdrawal
  - `123` 10-12B/10-12BA - Registration statements -  pursuant to section 12(b)
  - `124` 10-12G/10-12GA - Registration statements -  pursuant to section 12(g)
  - `125` 10-D/10-DA - Distribution reports by Asset-Backed issuers
  - `129` 15-12B/15-12BA - Notice of termination of registration statements -  pursuant to section 12(b)
  - `131` 15-12D/15-12DA - Notice of termination of registration of a class of securities under Section 12(d)
  - `130` 15-12G/15-12GA - Notice of termination of registration statements -  pursuant to section 12(g)
  - `132` 15-15D/15-15DA - Notice of suspension of duty to file reports
  - `1954` 24F-2NT - Registration of additional securities
  - `1936` 25 - Removal from listing
  - `1955` 25-NSE - Removal from listing
  - `1956` 253G1 - Information omitted from offering circular
  - `1957` 253G2 - Changes or additions to offering circular
  - `1958` 253G3 - Changes in offering circular
  - `1959` 253G4 - Late notification of changes in offering circular
  - `1960` 40-17G - Fidelity bond
  - `1961` 40-8F-2 - Application for deregistration
  - `1962` 424H - Preliminary prospectus for securities
  - `1963` 424I - Prospectus supplement for structured finance
  - `53` 424x - Prospectus filings
  - `157` 425 - Prospectus and communications in connection with business combination transactions
  - `1964` 485APOS - Registration statement for seperate accounts
  - `1965` 485BPOS - Registration statement for seperate accounts
  - `1966` 485BXT - New effective date for post-effective amendment
  - `1967` 486APOS - Post-effective amendment
  - `1968` 486BPOS - Registration statement
  - `1969` 486BXT - Post-effective amendment for investment funds
  - `1937` 487 - Pre-effective pricing amendment
  - `1938` 497 - Definitive materials
  - `1970` 497AD - Filing of Rule 482 advertising by certain investment companies
  - `1972` 497J - Certification of no change in definitive materials
  - `1973` 497K - Summary prospectus for open-end management investment companies
  - `127` 8-A12B/8-A12BA - Registration statements -  pursuant to section 12(b)
  - `128` 8-A12G/8-A12GA - Registration statements -  pursuant to section 12(g)
  - `1978` 8-K12B - Notification of registration of securities
  - `1979` 8-K12G3 - Notification of registration of securities for successor
  - `1980` 8-K15D5 - Assumption by successor of duty to report
  - `1981` AW - Withdrawal of amendment
  - `1982` AW WD - Withdrawal of a request for withdrawal of an amendment to a registration statement
  - `1983` C - Offering statement
  - `1984` C-TR - Termination of reporting
  - `1985` C-TR-W - Termination of reporting - withdrawal
  - `1986` C-U - Offering progress update
  - `1987` C-U-W - Offering progress update - withdrawal
  - `1988` C-W - Offering statement - withdrawal
  - `1989` C/A-W - Offering statement cancellation order - withdrawal
  - `1990` CB - Tender offer for foreign entity
  - `158` CERT - Certification by an Exchange Approving Securities for Listing
  - `1991` CFPORTAL - Funding portal application
  - `146` D/DA - Official notice of an offering of securities that is made without registration under the Securities Act in reliance on an exemption provided by Regulation D and Section 4(a)(5) under the Act
  - `1994` DEL AM - Delaying amendment
  - `1995` DOS - Non-public draft offering statement
  - `56` DRS/DRSA - Draft Registration Statement
  - `159` EFFECT – Effectiveness Notice
  - `1998` FWP - Free writing prospectus
  - `2059` MA - Annual report for municipal advisors
  - `1878` MA-A - Annual update of municipal advisors
  - `2000` MA-I - Application for municipal advisor registration for natural person
  - `2004` N-2 POSASR - Post-effective amendment for shelf-registered investment funds
  - `2005` N-2ASR - Automatic shelf registration for investment funds
  - `2006` N-VP - Registration for variable annuity separate accounts
  - `126` NT10-D/NT10DA - Notice of late filing of Form 10-D
  - `138` POS462B - Post-effective amendment to Securities Act Rule 462(b) registration statement
  - `139` POS462C - Post-effective amendment to a registration statement filed under Rule 462(c)
  - `133` POS8C - Post-effective amendment pursuant to Section 8(c)
  - `134` POSAM - Post-effective amendment to a registration statement that is not immediately effective upon filing
  - `135` POSAMI - Post-effective amendment (for filings made under the 1940 Act only)
  - `136` POSASR - Post-effective Amendment to an automatic shelf registration statement on Form S-3ASR or Form F-3ASR
  - `137` POSEX - Post-effective amendment filed solely to add exhibits to a registration statement
  - `2009` REVOKED - Commission order revoking registration
  - `54` RW or RW WD - Registration withdrawal request
  - `2013` S-3D - Registration of securities for dividend or interest reinvestment plan
  - `2014` S-3DPOS - Amendment to prior registration of securities for dividend or interest reinvestment plan - post-effective
  - `2015` S-6 - Registration of securities for unit investment trusts
  - `2016` S-8 - Registration of securities for employees
  - `2017` S-8 POS - Amendment to registration of securities for employees
  - `2018` S-B - Registration of securities for foreign governments or subdivision
  - `2019` S-BMEF - Addition of securities to prior registration of securities for foreign governments or subdivision
  - `47` S1 - Registration statements
  - `52` S11 - Registration statements - real estate companies
  - `49` S3 - Automatic shelf registrations
  - `48` S3 - Registration statements
  - `51` S4 - Registration statements - banks
  - `50` S4 - Registration statements - business combinations
  - `2023` SBSE - Security-based swap entity registration
  - `2024` SBSE-A - Security-based swap dealer registration
  - `2025` SBSE-BD - Broker-dealer security-based swap registration
  - `2026` SBSE-C - Security-based swap compliance report
  - `2028` SBSEF - Security-based swap execution facility
  - `2029` SBSEF-W - Security-based swap execution facility - withdrawal
  - `2030` SF-3 - Registration statement
  - `2031` T-3 - Application for qualification of trust indentures
- `55` Ownership Statements (20)
  - `153` 13F-HR/13F-HRA - Form 13F Holdings Report
  - `154` 13F-NT/13F-NTA - Form 13F Notice
  - `2041` N-MFP2 - Monthly schedule of portfolio holdings
  - `2042` N-MFP3 - Monthly portfolio holdings report for money market funds
  - `2043` NPORT-EX - Portfolio holdings exhibit
  - `2044` NPORT-P - Monthly portfolio investments report
  - `2045` NT 11-K - Late filing notification for annual report of employee stock purchase, savings and similar
  - `2046` NT NPORT-P - Late monthly portfolio investments report
  - `142` SC 13D - ≥5% ownership disclosure by active investor
  - `143` SC 13G - ≥5% ownership disclosure by passive investor
  - `144` SC13E1/SC13E1A - Ownership - Rule 13(e)(1)
  - `145` SC13E3/SC13E3A - Ownership - going private transaction reports
  - `61` SC14D9/SC14D9A - Solicitation
  - `148` SC14D9C - Written communication by the subject company relating to a third party tender offer
  - `62` SC14F1/SC14F1A - Change in directors
  - `63` SCTOC - Communication relating to tender offer
  - `65` SCTOI/SCTOI/A - Issuer tender offer statements
  - `64` SCTOT/SCTOTA - Third party tender offer statements
  - `155` SH-ER/SH-ERA - Weekly Form SH Entries Report Filed by Institutional Investment Managers
  - `156` SH-NT/SH-NTA - Weekly Form SH Notice Report Filed by Institutional Investment Managers
- `1300` Investment Company forms (40)
  - `1340` 11K/11K/A
  - `1341` 11KT/11KT/A
  - `1342` 40-APP/40-APP/A
  - `1301` N-1/N-1/A
  - `1302` N-14 8C/N-14 8C/A
  - `1303` N-14/N-14/A
  - `1304` N-14MEF
  - `1305` N-18F1/N-18F1/A
  - `1306` N-1A/N-1A/A
  - `1307` N-2/N-2/A
  - `1308` N-23C-2/N-23C-2/A
  - `1309` N-23C3A/N23C3A/A
  - `1310` N-23C3B/N23C3B/A
  - `1311` N-23C3C/N23C3C/A
  - `1312` N-27D-1/N-27D-1/A
  - `1313` N-2MEF
  - `1314` N-3/N-3/A
  - `1315` N-30B-2
  - `1316` N-30D/N-30D/A
  - `1317` N-4/N-4/A
  - `1318` N-5/N-5/A
  - `1319` N-54A/N-54A/A
  - `1320` N-54C/N-54C/A
  - `1321` N-6/N-6/A
  - `1322` N-6F/N-6F/A
  - `1323` N-8A/N-8A/A
  - `1324` N-8B-2/N-8B-2/A
  - `1325` N-8B-3/N-8B-3/A
  - `1326` N-8B-4/N-8B-4/A
  - `1328` N-8F NTC
  - `1329` N-8F ORDR
  - `1327` N-8F/N-8F/A
  - `1343` N-CEN/N-CEN/A
  - `1332` N-CR/N-CR/A
  - `1330` N-CSR/N-CSR/A
  - `1331` N-CSRS/NCSRS/A
  - `1333` N-PX/N-PX/A
  - `1334` N-Q/N-Q/A
  - `1338` NSAR-BT/NSARBT/A
  - `1339` NSAR-U/NSARU/A
- `2100` Form ADV (3)
  - `2101` Part 1 – Firm Information & Disclosures
  - `2102` Part 2A/Part 2B – Firm Brochures & Supplements
  - `2103` Part 3 – Customer Relationship Summary (CRS)
- `500` Insider Ownership Forms (4)
  - `149` 144/144A - Insider - report of proposed sale of securities
  - `150` 3/3A - Insider - initial statement of beneficial securities
  - `151` 4/4A - Insider - changes in beneficial securities
  - `152` 5/5A - Insider - annual report of changes in beneficial securities
- `1600` FDIC Filings (14)
  - `1601` 10K/10KA - Annual filings
  - `1602` 10Q/10QA - Quarterly filings
  - `1604` 12B-25 - Notice of Late Filing
  - `1610` 15-12G/15-12GA - Notice of termination of registration statements - pursuant to section 12(g)
  - `1603` 8K/8KA - Event filings
  - `1608` F-10/F-10A - General Registration Statement
  - `1611` F-25 - Notification of Removal from Listing or Registration under Section 12(b)
  - `1609` F-8A - Registration of Certain Classes of Securities
  - `1605` FDIC-CORRESP - Non Public Correspondence Submitted to FDIC Accounting and Securities Disclosure Section
  - `1606` FDIC-DEF - Definitive Proxy/Information Statements
  - `1614` FDIC-OTHER - Other Required Filings under the Securities Exchange Act of 1934 Not Specifically Listed Above
  - `1607` FDIC-PRELIM - Preliminary Proxy/Information Statements
  - `1612` SC13D/SC13DA - Beneficial ownership reports
  - `1613` SC13G/SC13GA - Beneficial ownership reports
- `1700` FERC Filings (6)
  - `1701` Electric Utilities - Annual Reports (F1,1-F)
  - `1702` Electric, Gas, Hydropower - Quarterly Reports (Form 3-Q)
  - `1703` Natural Gas Utilities - Annual Reports (Form 2,2-A)
  - `1704` Oil Pipelines - Annual Reports (Form 6)
  - `1705` Oil Pipelines - Quarterly Reports (Form 6-Q)
  - `1706` Service Utilities - Annual Reports (Form 60)
- `1800` Other SEC Filings (66)
  - `1804` 1-K - Annual reports and special financial reports
  - `1805` 1-SA - Semiannual report
  - `1806` 1-U - Material disclosure
  - `1808` 17AD-27 - Transfer agent compliance filing
  - `1809` 18-K - Annual report for foreign government or political subdivision
  - `1812` 305B2 - Statement of eligibility as a trustee
  - `1816` 40-17F1 - Custody rule compliance for investment companies
  - `1817` 40-17F2 - Certificate of accounting of securities in custody of management investment companies
  - `1818` 40-17GCS - Compliance report for custody of securities
  - `1823` 40-24B2 - Sales literature
  - `1824` 40-33 - Investment company filing
  - `1825` 40-6B - Exemption request for investment companies
  - `1827` 40-8B25 - Exemption request for investment companies
  - `1828` 40-OIP - Order instituting proceedings
  - `1830` 497VPI - Prospectus update for variable annuity contracts
  - `1831` 497VPSUB - Variable insurance product supplement
  - `1832` 497VPU - Prospectus update for variable insurance products
  - `1833` 6B NTC - Exemption notice under Securities Act
  - `1834` 6B ORDR - Exemption order under Securities Act
  - `1837` 8F-2 NTC - Deregistration notice for investment companies
  - `1838` 8F-2 ORDR - Deregistration order for investment companies
  - `1840` ABS-15G - Asset-backed securitizer report
  - `1841` ABS-EE - Asset-backed securities data disclosure
  - `1847` ANNLRPT - Annual report
  - `1848` APP NTC - Application notice
  - `1849` APP ORDR - Application order notice
  - `1850` APP WD - Application for withdrawal
  - `1851` ARS - Scanned paper annual report submission
  - `1852` ATS-N - Alternative trading system - notice
  - `1853` ATS-N-C - Alternative trading system - certification
  - `1854` ATS-N-W - Alternative trading system - withdrawal
  - `1855` ATS-N/CA - Alternative trading system notice - compliance
  - `1856` ATS-N/MA - Alternative trading system notice - material change
  - `1857` ATS-N/OFA - Alternative trading system notice - offer
  - `1858` ATS-N/UA - Alternative trading system notice - updated
  - `1859` C-AR - Annual report
  - `1860` C-AR-W - Annual report - withdrawal
  - `1871` DSTRBRPT - Distribution report for asset-backed securities
  - `1872` F-N - Appointment of U.S. agent for foreign funds
  - `1873` F-X - Appointment of agent for service of process and undertaking
  - `1877` IRANNOTICE - Notice required by Iran Threat Reduction and Syria Human Rights Act of 2012
  - `1879` N-VPFS - Financial statement filing for variable annuity accounts
  - `1881` NRSRO-CE - Credit rating agency compliance report
  - `1882` NRSRO-UPD - Update by a credit rating agency
  - `1886` NT 15D2 - Notice of suspension under 15D-2
  - `1887` NT N-CEN - Notice of late N-CEN filing
  - `1890` NT N-MFP2 - Notice of late N-MFP2 filing
  - `1891` NT NPORT-EX - Notice of exempt N-PORT filing
  - `1892` NT-NCEN - Late N-CEN filing
  - `1893` NT-NCSR - Late N-CSR filing
  - `1895` NTFNCEN - Notice of late N-CEN filing
  - `1896` NTFNCSR - Notice of late N-CSR filing
  - `1899` OIP NTC - Notice of proceedings
  - `1900` OIP ORDR - Order instituting proceedings
  - `1901` QRTLYRPT - Quarterly report
  - `1904` SC 14N - Shareholder nomination filing
  - `1801` SD/SDA – Specialized Disclosure Reports
  - `1906` SE - Paper format submission by electronic filter
  - `1907` SF-1 - Structured finance registration
  - `1908` SF-1MEF - Structured finance registration - automatic
  - `1910` SP 15D2 - Suspension of duty to file reports
  - `1911` SPDSCL - Securities disclosure report
  - `1912` T-6 - Trust indenture application
  - `1913` TA-1 - Registration of transfer agent
  - `1914` TA-2 - Annual disclosure by bank or non-bank Transfer Agent
  - `1802` X-17A-5/X-17A-5A – FOCUS Reports

### Global Filings

**GLOBAL_FILINGS** Global Filings (4) — expands to `1001`, `1004`, `1006`, `1008`

- `1001` Annual and Interim Reports (2)
  - `1002` Annual Reports
  - `1003` Interim Reports
- `1004` M&A and Ownership Documents (3)
  - `101203` Dividends, Repurchases, Capital Changes
  - `101001` Mergers & Acquisitions
  - `101102` Ownership
- `1006` Prospectus and Registration Documents (4)
  - `101304` Prospectus - Debt
  - `101405` Prospectus - Equity and M&A
  - `101506` Prospectus - General
  - `101607` Registrations
- `1008` Information Circulars and IR Releases (3)
  - `101708` IR/Press Releases
  - `101910` Other Information Circulars
  - `101809` Proxy & Information

### Companies House Filings

`20500` Companies House Filings (7)

- `20501` Accounts
- `20502` Confirmation Statements / Annual Returns
- `20503` Capital
- `20504` Incorporation
- `20505` Officers
- `20506` Charges
- `20507` Miscellaneous

### Press Releases

`1030` Press Releases (7)

- `1031` Corporate Earnings
- `1032` Conference Calls
- `1033` Mergers and Acquisitions
- `1034` Dividends
- `1035` Stock Buybacks
- `1037` Private Company
- `1036` Miscellaneous Subjects

### Event Transcripts

`12000` Event Transcripts (9)

- `12014` T/AS - Analyst/Investor/Shareholder Meetings
- `12004` T/CP - Company Conference Presentations
- `12001` T/E - Earnings Calls
- `12017` T/FI - Fixed Income Calls
- `12006` T/G - Guidance/Update/Interim Calls
- `1202022` T/RMF - Prepared Remarks & Follow Ups
- `12009` T/S - Sales/Trading Statement Calls
- `1202023` T/SP - Speeches
- `12011` T/SS - M&A, Special Situation Calls

### ESG

`11000` ESG (7)

- `11001` Sustainability / CSR reports
- `11002` Environmental, Health and Safety reports
- `11003` Social reports
- `11004` GRI reports
- `11005` Carbon Disclosure reports
- `11006` Other topic-specific reports
- `11007` ESG Presentations

### Presentations & Other

`68` Presentations & Other (6)

- `76002` Earnings Presentations
- `76005` Fact Sheets
- `76001` Investor Presentations
- `76003` Miscellaneous Company Publications
- `76006` News, Blogs, White Papers, Case Studies
- `76004` Supplemental Financials

## News

Group id **NEWS** — expands to `20000`, `22000`, `17000`, `19000`, `18000`.

### Trade Publications

`20000` Trade Publications (13)

- *covers 13 individual sources — filter with `20000`, they have no usable ids of their own*

### Thought Leadership

`22000` Thought Leadership (8)

- *covers 8 individual sources — filter with `22000`, they have no usable ids of their own*

### Business News

`17000` Business News (7)

- *covers 7 individual sources — filter with `17000`, they have no usable ids of their own*

### Markets News

`19000` Markets News (158)

- *covers 158 individual sources — filter with `19000`, they have no usable ids of their own*

### General News

`18000` General News (7)

- *covers 7 individual sources — filter with `18000`, they have no usable ids of their own*

## Regulatory

Group id **REGULATORY** — expands to `15000`, `13000`, `14000`, `16100`, `16000`.

### Macroeconomic

`15000` Macroeconomic (238)

- *covers 238 individual sources — filter with `15000`, they have no usable ids of their own*

### Healthcare & Life Science

`13000` Healthcare & Life Science (272)

- *covers 272 individual sources — filter with `13000`, they have no usable ids of their own*

### Energy & Utilities

`14000` Energy & Utilities (137)

- *covers 137 individual sources — filter with `14000`, they have no usable ids of their own*

### Judicial

`16100` Judicial (7)

- *covers 7 individual sources — filter with `16100`, they have no usable ids of their own*

### Other Regulatory & NGOs

`16000` Other Regulatory & NGOs (313)

- *covers 313 individual sources — filter with `16000`, they have no usable ids of their own*

## Intellectual Property

Group id **Intellectual_Property** — expands to `24000`, `23000`.

### Patent News

`24000` Patent News (85)

- *covers 85 individual sources — filter with `24000`, they have no usable ids of their own*

### Patents

`23000` Patents (8)

- *covers 8 individual sources — filter with `23000`, they have no usable ids of their own*

## Internal Content

Group id **INTERNAL_CONTENT** — expands to `1070`, `1061`, `1062`, `1067`, `1090`, `8000`, `1063`, `1064`, `1065`, `1066`, `1068`, `1097` … +4 more.

### Enterprise Sync

**ENTERPRISE_SYNC** Enterprise Sync (1) — expands to `1070`

- `1070` All Files

### Emailed In

`1061` Emailed In


### Uploads

`1062` Uploads


### WebClipper

`1067` WebClipper


### Notebook

`1090` Notebook


### RSS Feeds

`8000` RSS Feeds


### Evernote

`1063` Evernote


### OneNote

`1064` OneNote


### SharePoint

`1065` SharePoint


### FileSync

`1066` FileSync


### Box

`1068` Box


### Gong

`1097` Gong


### Google Drive

`1099` Google Drive


### Egnyte

`1100` Egnyte


### Notion

`1103` Notion


### AmazonS3

`1104` AmazonS3
