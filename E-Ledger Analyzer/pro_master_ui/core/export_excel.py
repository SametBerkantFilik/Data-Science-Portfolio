import pandas as pd
import os

def export_to_excel(veri_dict, klasor):
    """
    Her tabloyu ayrı Excel dosyası olarak dışa aktarır.
    """
    for ad, veri in veri_dict.items():
        df = pd.DataFrame(veri)
        yol = os.path.join(klasor, f"{ad}.xlsx")
        df.to_excel(yol, index=False)
    return True