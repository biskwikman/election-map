import geopandas as gpd
import openpyxl
import pandas as pd

pd.set_option('display.max_columns', None)

def load_voter_turnout(voter_turnout_single_path, voter_turnout_proportional_path):
    wb = openpyxl.load_workbook(voter_turnout_single_path)
    ws = wb.active

    print("loading voter turnout data...")
    df_pref_turnout_single = pd.DataFrame(
        {
            "pref_name": [cell.value for cell in ws["A"][6:]],
            "men_turnout_single_2026": [cell.value for cell in ws["B"][6:]],
            "women_turnout_single_2026": [cell.value for cell in ws["C"][6:]],
            "total_turnout_single_2026": [cell.value for cell in ws["D"][6:]],
        }
    )
    wb.close()

    wb = openpyxl.load_workbook(voter_turnout_proportional_path)
    ws = wb.active

    pref_names = [cell.value for cell in ws["B"][5:]]
    idxs_to_drop =[i for i, x in enumerate(pref_names) if x in ["計", "合計"]]
    pref_names = [item for idx, item in enumerate(pref_names) if idx not in idxs_to_drop]
    df_pref_turnout_proportional = pd.DataFrame(
        {
            "pref_name": pref_names,
            "men_turnout_proportional_2026": [item for idx, item in enumerate([cell.value for cell in ws["C"][5:]]) if idx not in idxs_to_drop],
            "women_turnout_proportional_2026": [item for idx, item in enumerate([cell.value for cell in ws["D"][5:]]) if idx not in idxs_to_drop],
            "total_turnout_proportional_2026": [item for idx, item in enumerate([cell.value for cell in ws["E"][5:]]) if idx not in idxs_to_drop],
        }
    )
    wb.close()

    df_pref_turnout = df_pref_turnout_single.merge(df_pref_turnout_proportional, on="pref_name")
    return df_pref_turnout
