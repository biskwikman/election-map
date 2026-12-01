import geopandas as gpd
import openpyxl
import pandas as pd

def load_pref_party_votes(party_votes_by_pref_single_path, party_votes_by_pref_district_proportional_path):
    print("loading party votes data...")
    # Prefecture level single votes
    wb = openpyxl.load_workbook(party_votes_by_pref_single_path)
    ws = wb.active

    df_pref_party_votes_single = pd.DataFrame(
        {
            "pref_name": [cell.value for cell in ws["A"][5:52]],
            "自由民主党": [cell.value for cell in ws["D"][5:52]],
            "中道改革連合": [cell.value for cell in ws["G"][5:52]], 
            "日本維新の会": [cell.value for cell in ws["J"][5:52]], 
            "国民民主党": [cell.value for cell in ws["M"][5:52]], 
            "参政党": [cell.value for cell in ws["D"][58:105]], 
            "日本共産党": [cell.value for cell in ws["G"][58:105]], 
            "令和新選組": [cell.value for cell in ws["J"][58:105]], 
            "減税日本・ゆうこく連合": [cell.value for cell in ws["M"][58:105]], 
            "日本保守党": [cell.value for cell in ws["D"][111:158]], 
            "社会民主党": [cell.value for cell in ws["G"][111:158]], 
            "チームみらい": [cell.value for cell in ws["J"][111:158]], 
            "無所属": [cell.value for cell in ws["M"][111:158]], 
            "諸派": [cell.value for cell in ws["D"][164:211]], 
        }
    )
    wb.close()

    df_pref_party_votes_single["most_votes"] = df_pref_party_votes_single.iloc[:, 1:-1].idxmax(axis=1)
    df_pref_party_votes_single = df_pref_party_votes_single.add_suffix("_s").rename(columns={"pref_name_s": "pref_name"})

    # Prefecture level proportional votes
    wb = openpyxl.load_workbook(party_votes_by_pref_district_proportional_path)
    ws = wb.active

    df_pref_party_votes_proportional = pd.DataFrame(
        {
            "pref_name": [cell.value for cell in ws["B"][5:61]],
            "自由民主党": [cell.value for cell in ws["C"][5:61]],
            "中道改革連合": [cell.value for cell in ws["D"][5:61]],
            "日本維新の会": [cell.value for cell in ws["E"][5:61]],
            "国民民主党": [cell.value for cell in ws["F"][5:61]],
            "参政党": [cell.value for cell in ws["G"][5:61]],
            "日本共産党": [cell.value for cell in ws["H"][5:61]],
            "令和新選組": [cell.value for cell in ws["C"][65:121]],
            "減税日本・ゆうこく連合": [cell.value for cell in ws["D"][65:121]],
            "日本保守党": [cell.value for cell in ws["E"][65:121]],
            "社会民主党": [cell.value for cell in ws["F"][65:121]],
            "チームみらい": [cell.value for cell in ws["G"][65:121]],
            "安楽死制度を考える会": [cell.value for cell in ws["H"][65:121]],
        }
    )
    wb.close()

    df_pref_party_votes_proportional = df_pref_party_votes_proportional[df_pref_party_votes_proportional["pref_name"] != "計"].reset_index(drop=True)
    df_pref_party_votes_proportional["most_votes"] = df_pref_party_votes_proportional.iloc[:, 1:-1].idxmax(axis=1)
    df_pref_party_votes_proportional = df_pref_party_votes_proportional.add_suffix("_p").rename(columns={"pref_name_p": "pref_name"})

    # Join dfs
    df_pref_party_votes = df_pref_party_votes_single.merge(df_pref_party_votes_proportional, on="pref_name")
    return df_pref_party_votes
