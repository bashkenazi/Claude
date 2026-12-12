# Weekly refresh: stock signals backtest

The scheduled task "Stock signals backtest refresh" runs this every Sunday. A person can run it too. It takes about 10 tool calls and needs no input. It never changes the Snowflake views, and it touches no Tech Daily file other than `li/bt.json`.

Needs: the SRS MCP `snowflake` tool, the claude-artifacts tools (`get_artifact`, `read_file`, `publish_files`), bash with python3 (pandas, numpy) and curl, and this repository.

Artifact: Bobby Tech Daily, slug `1c5dbf57-f845-4522-a1af-9ad046ecd7b9`.

## Steps

1. **Work folder.** `W=$(mktemp -d)` and `mkdir -p $W/raw $W/out`.

2. **Export from Snowflake.** Run these three statements with the SRS MCP `snowflake` tool, one call each:

```sql
copy into @SRS_ANALYSTS.BOBBY_ASHKENAZI.LI_BT_STAGE/x/panel.json.gz from (select object_construct_keep_null('k',stock_key,'w',wk,'px',px,'ma',ma40,'ext',ext40,'m13',mom13,'r13',rel13,'m121',mom12_1,'dd',dd52,'rsi',rsi14,'vr',volr,'ta',trend_age,'rr',rev_rev13,'er',eps_rev13,'pe',pe_ntm,'pz',pe_z3y,'cr',crowd,'cc',crowd_chg13,'fx13',fx13,'fx26',fx26,'fa13',fa13,'fa26',fa26,'fdd',fdd26) from SRS_ANALYSTS.BOBBY_ASHKENAZI.LI_BT_P) file_format=(type=json compression=gzip) single=true overwrite=true max_file_size=1000000000
```

```sql
copy into @SRS_ANALYSTS.BOBBY_ASHKENAZI.LI_BT_STAGE/x/kpi.json from (select object_construct_keep_null('k',k.stock_key,'m',k.met,'kpi',k.kpi_name,'va',k.va_company_id,'vat',m.vaticker,'bbg',m.bbg) from SRS_ANALYSTS.BOBBY_ASHKENAZI.LI_BT_MAP m left join SRS_ANALYSTS.BOBBY_ASHKENAZI.LI_BT_KPI k on k.stock_key=m.stock_key) file_format=(type=json compression=none) single=true overwrite=true
```

```sql
select get_presigned_url(@SRS_ANALYSTS.BOBBY_ASHKENAZI.LI_BT_STAGE, 'x/panel.json.gz', 3600) a, get_presigned_url(@SRS_ANALYSTS.BOBBY_ASHKENAZI.LI_BT_STAGE, 'x/kpi.json', 3600) b
```

3. **Download.**
   - Fetch the panel: `curl -sf -o $W/raw/panel.json.gz '<a>'`.
   - Fetch the KPI list: `curl -sf -o $W/raw/kpi.json '<b>'`.
   - Check the panel: it should hold about 115,000+ lines, and the latest `w` should be the last Friday.
   - The links expire in an hour, and they are credentials, so do not print them or write them anywhere else.

4. **Sector and tier names.** Read the artifact's `li/data.json` (`read_file` with `paths: ["li/data.json"]`) and copy it to `$W/li_data.json`.

5. **Build.**
   - Run `python3 -I build_bt.py $W` from this folder.
   - It should print `stocks 14x`. If fewer than 140 stocks come out, stop and report.

6. **Publish.**
   - `get_artifact` the slug to get the live version and its `read` value.
   - `publish_files` with `files: [{"as": "li/bt.json", "path": "$W/out/bt.json"}]`, `base_version` = the live version, label `Stock signals refresh YYYY-MM-DD`, plus `shared_live` if `read` is not `owner`.
   - On a version conflict, get the live version again and retry once.

7. **Report.** One short message:
   - the as-of date;
   - stocks built;
   - counts of each current read (positive, negative, neutral or mixed);
   - names whose read changed since last week, from the old `li/bt.json`, which you can read before publishing to compare;
   - any step that failed.

## If something fails
- **Snowflake error:** report it and stop; leave the page as it is.
- **Price feed stale:** if the latest week is more than 10 days old, publish nothing and say so.
- **Fewer names than last week:** list the missing keys in the report.
