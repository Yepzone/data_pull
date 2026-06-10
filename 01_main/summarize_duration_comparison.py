"""
汇总两个统计文件的数据，将相同任务的各指标数值相加合并为一张表。

文件1: 02_output/任务完成情况统计.csv  (完整版 / Full版)
文件2: 04_v25_analysis/v2.5任务完成情况统计_new.csv  (v2.5版)

按任务ID对齐，将记录数和各时长字段累加后输出。
运行前会自动调用 generate_full_stats.py 和 generate_v25_stats.py 生成最新数据。
"""

import pandas as pd
import subprocess
import sys
import datetime
from pathlib import Path

BASE_DIR = Path(__file__).parent.parent

FILE_FULL = BASE_DIR / "02_output" / "任务完成情况统计.csv"
FILE_V25  = BASE_DIR / "04_v25_analysis" / "v2.5任务完成情况统计_new.csv"
OUTPUT_DIR = BASE_DIR / "02_output"
TASK_DESIGN_XLSX = BASE_DIR / "家庭任务设计 (4).xlsx"

SCRIPT_FULL = BASE_DIR / "01_main" / "generate_full_stats.py"
SCRIPT_V25  = BASE_DIR / "01_main" / "generate_v25_stats.py"


def run_script(path: Path) -> None:
    print(f"[RUN] {path.name}")
    result = subprocess.run(
        [sys.executable, str(path)],
        capture_output=False,
    )
    if result.returncode != 0:
        raise RuntimeError(f"Script failed: {path.name}, exit code {result.returncode}")
    print(f"[OK]   {path.name}\n")


def load_stats(path: Path) -> pd.DataFrame:
    for enc in ("utf-8-sig", "utf-8", "gbk"):
        try:
            df = pd.read_csv(path, encoding=enc)
            df.columns = df.columns.str.strip()
            return df
        except UnicodeDecodeError:
            continue
    raise ValueError(f"Cannot decode: {path}")


def build_merged_table() -> pd.DataFrame:
    df_full = load_stats(FILE_FULL)
    df_v25  = load_stats(FILE_V25)

    # Load task design Excel to get the intended sort order
    df_id = pd.read_excel(TASK_DESIGN_XLSX)
    df_id = df_id[["序号", "任务ID"]].copy()
    df_id["序号"] = pd.to_numeric(df_id["序号"], errors="coerce")
    df_id = df_id.dropna(subset=["序号", "任务ID"])
    # Build task_id -> sort_order mapping
    sort_order = dict(zip(df_id["任务ID"].astype(str).str.strip(), df_id["序号"].astype(int)))

    # Remove 汇总 rows (check both 任务ID and 中文名 columns)
    def is_summary(row):
        tid = str(row.get("任务ID", "")).strip()
        name = str(row.get("中文名", "")).strip()
        return ("汇总" in tid) or ("汇总" in name)

    df_full = df_full[~df_full.apply(is_summary, axis=1)].copy()
    df_v25  = df_v25[~df_v25.apply(is_summary, axis=1)].copy()

    # Also remove rows with 汇总 in 中文名 from v2.5 source (summary row mixed with NaN taskID)
    df_v25 = df_v25[df_v25["中文名"].astype(str).str.strip() != "汇总"].copy()

    # Extract unmapped rows from Full BEFORE filtering them out.
    # Full NaN rows contain real unmapped task data (e.g. "叠衣服" 388h, etc.)
    df_full_unmapped = df_full[df_full["任务ID"].isna()].copy()

    # Remove rows with empty/NaN 任务ID from Full only for the merge.
    # v2.5 NaN rows are kept (they are legitimate unmapped task records).
    df_full = df_full[df_full["任务ID"].notna() & (df_full["任务ID"].astype(str).str.strip() != "")].copy()

    # Standardise Full column names
    df_full.rename(columns={
        "有效时长总和(分钟)": "有效时长_分钟",
        "有效时长总和(小时)": "有效时长_小时",
    }, inplace=True)

    # Standardise v2.5 column names
    df_v25.rename(columns={
        "有效时长(分钟)": "有效时长_分钟",
        "有效时长(小时)": "有效时长_小时",
    }, inplace=True)

    # Numeric columns to sum
    num_cols = [
        "记录数",
        "原始上送时长(分钟)",
        "原始上送时长(小时)",
        "有效时长_分钟",
        "有效时长_小时",
    ]

    # Convert to numeric
    for col in num_cols:
        if col in df_full.columns:
            df_full[col] = pd.to_numeric(df_full[col], errors="coerce").fillna(0)
        if col in df_v25.columns:
            df_v25[col] = pd.to_numeric(df_v25[col], errors="coerce").fillna(0)

    # Outer merge on 任务ID
    merged = pd.merge(
        df_full[["任务ID", "中文名", "英文名", "记录数",
                 "原始上送时长(分钟)", "原始上送时长(小时)",
                 "有效时长_分钟", "有效时长_小时", "状态", "来源"]],
        df_v25[["任务ID", "中文名", "英文名", "记录数",
                "原始上送时长(分钟)", "原始上送时长(小时)",
                "有效时长_分钟", "有效时长_小时", "状态"]],
        on="任务ID",
        how="outer",
        sort=True,
        suffixes=("", "_v25"),
    )

    # Fill in 中文名/英文名 from whichever side has it
    merged["中文名"] = merged["中文名"].fillna(merged["中文名_v25"])
    merged["英文名"] = merged["英文名"].fillna(merged["英文名_v25"])
    merged.drop(columns=["中文名_v25", "英文名_v25"], inplace=True)

    # Fill NaN numeric with 0 before summing
    for col in num_cols:
        if col in merged.columns:
            merged[col] = pd.to_numeric(merged[col], errors="coerce").fillna(0)
        v25_col = col + "_v25"
        if v25_col in merged.columns:
            merged[v25_col] = pd.to_numeric(merged[v25_col], errors="coerce").fillna(0)
            # Sum the two columns
            merged[col] = merged[col] + merged[v25_col]
            merged.drop(columns=[v25_col], inplace=True)

    # Merge 状态: prefer Full's non-empty status, else v2.5
    if "状态_v25" in merged.columns:
        merged["状态"] = merged["状态"].fillna("")
        merged["状态_v25"] = merged["状态_v25"].fillna("")
        mask = merged["状态"].astype(str).str.strip() == ""
        merged.loc[mask, "状态"] = merged.loc[mask, "状态_v25"]
        merged.drop(columns=["状态_v25"], inplace=True)

    # Merge 来源: keep non-empty
    if "来源" in merged.columns:
        merged["来源"] = merged["来源"].fillna("")
    if "来源_v25" in merged.columns:
        merged["来源_v25"] = merged["来源_v25"].fillna("")
        if "来源" in merged.columns:
            mask = merged["来源"].astype(str).str.strip() == ""
            merged.loc[mask, "来源"] = merged.loc[mask, "来源_v25"]
        merged.drop(columns=["来源_v25"], inplace=True)

    # Rename columns back to original style
    merged.rename(columns={
        "有效时长_分钟": "有效时长(分钟)",
        "有效时长_小时": "有效时长(小时)",
    }, inplace=True)

    # Separate HM_ tasks and unmapped tasks
    df_mapped = merged[merged["任务ID"].astype(str).str.startswith("HM_")].copy()
    df_extra  = merged[~merged["任务ID"].astype(str).str.startswith("HM_")].copy()

    # Sort by the order defined in 家庭任务设计表 (Excel 序号)
    df_mapped["_sort_key"] = df_mapped["任务ID"].astype(str).str.strip().map(sort_order)
    df_mapped.sort_values(["_sort_key", "任务ID"], inplace=True)
    df_mapped.drop(columns=["_sort_key"], inplace=True)
    df_mapped.reset_index(drop=True, inplace=True)
    df_mapped.insert(0, "序号", range(1, len(df_mapped) + 1))

    # Rename Full unmapped columns to match merged standard names
    df_full_unmapped.rename(columns={
        "有效时长总和(分钟)": "有效时长(分钟)",
        "有效时长总和(小时)": "有效时长(小时)",
    }, inplace=True)
    for c in ["记录数", "原始上送时长(分钟)", "原始上送时长(小时)", "有效时长(分钟)", "有效时长(小时)"]:
        if c in df_full_unmapped.columns:
            df_full_unmapped[c] = pd.to_numeric(df_full_unmapped[c], errors="coerce").fillna(0)
    # Align columns to match merged structure
    aligned_cols = [col for col in merged.columns if col in df_full_unmapped.columns]
    df_full_unmapped = df_full_unmapped[aligned_cols]
    # Fill missing columns with zeros or empty strings
    for c in merged.columns:
        if c not in df_full_unmapped.columns:
            df_full_unmapped[c] = 0.0 if c not in ["任务ID", "中文名", "英文名", "状态", "来源"] else ""

    # Append Full unmapped rows to the end of df_extra
    if len(df_full_unmapped) > 0:
        df_extra = pd.concat([df_extra, df_full_unmapped], ignore_index=True)

    if len(df_extra) > 0:
        df_extra.reset_index(drop=True, inplace=True)
        df_extra.insert(0, "序号", range(len(df_mapped) + 1, len(df_mapped) + len(df_extra) + 1))

    final = pd.concat([df_mapped, df_extra], ignore_index=True)

    # Re-order columns
    ordered = [
        "序号", "任务ID", "中文名", "英文名",
        "记录数",
        "原始上送时长(分钟)",
        "原始上送时长(小时)",
        "有效时长(分钟)",
        "有效时长(小时)",
        "状态", "来源",
    ]
    ordered = [c for c in ordered if c in final.columns]
    extra_cols = [c for c in final.columns if c not in ordered]
    final = final[ordered + extra_cols]

    return final


def print_summary(df: pd.DataFrame) -> None:
    print("=" * 90)
    print(f"{'TaskID':<18} {'CN Name':<18} {'Records':>9} {'Raw(h)':>9} {'Eff(h)':>9}")
    print("-" * 90)
    for _, row in df.iterrows():
        tid   = str(row.get("任务ID", "")).strip()
        name  = str(row.get("中文名", "")).strip()[:17]
        rec   = row.get("记录数", 0)
        raw_h = row.get("原始上送时长(小时)", 0)
        eff_h = row.get("有效时长(小时)", 0)
        print(f"{tid:<18} {name:<18} {rec:>9,.0f} {raw_h:>9,.2f} {eff_h:>9,.2f}")


def main():
    print("=" * 60)
    print("MERGE: Full + v2.5 Duration Statistics")
    print("=" * 60)

    print("\n== Phase 1: Generate source data ==\n")
    run_script(SCRIPT_FULL)
    run_script(SCRIPT_V25)

    print("== Phase 2: Merge and sum tables ==\n")
    final = build_merged_table()

    print_summary(final)

    # Totals: sum ALL rows (HM_ tasks + unmapped from v2.5), not just HM_ rows
    all_rows     = final[~final["任务ID"].astype(str).str.contains("汇总", na=False)]
    std_rows     = final[final["任务ID"].astype(str).str.startswith("HM_")]
    total_rec    = all_rows["记录数"].sum()
    total_raw_m  = all_rows["原始上送时长(分钟)"].sum()
    total_raw_h  = all_rows["原始上送时长(小时)"].sum()
    total_eff_m  = all_rows["有效时长(分钟)"].sum()
    total_eff_h  = all_rows["有效时长(小时)"].sum()

    print("\n" + "=" * 60)
    print("TOTALS (all rows including unmapped)")
    print("-" * 60)
    print(f"  HM_ tasks records:   {std_rows['记录数'].sum():>15,.0f}")
    print(f"  Unmapped records:    {total_rec - std_rows['记录数'].sum():>15,.0f}")
    print(f"  Total records:       {total_rec:>15,.0f}")
    print(f"  Raw Duration:        {total_raw_h:>15,.2f} h  ({total_raw_m:,.2f} min)")
    print(f"  Effective:           {total_eff_h:>15,.2f} h  ({total_eff_m:,.2f} min)")
    print(f"  Effective days:       {total_eff_h/24:>15,.2f} days")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    out_path = OUTPUT_DIR / f"总时长汇总合并_{timestamp}.csv"

    # Append summary row
    summary_row = {col: 0.0 for col in final.columns}
    summary_row["序号"] = ""
    summary_row["任务ID"] = "汇总"
    summary_row["中文名"] = ""
    summary_row["英文名"] = ""
    summary_row["记录数"] = total_rec
    summary_row["原始上送时长(分钟)"] = total_raw_m
    summary_row["原始上送时长(小时)"] = total_raw_h
    summary_row["有效时长(分钟)"] = total_eff_m
    summary_row["有效时长(小时)"] = total_eff_h
    summary_row["状态"] = ""
    summary_row["来源"] = ""

    out_df = pd.concat([final, pd.DataFrame([summary_row])], ignore_index=True)
    out_df.to_csv(out_path, index=False, encoding="utf-8-sig")
    print(f"\nSaved: {out_path}")


if __name__ == "__main__":
    main()
