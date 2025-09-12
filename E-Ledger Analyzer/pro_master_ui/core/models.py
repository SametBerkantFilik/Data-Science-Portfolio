from dataclasses import dataclass, field
from typing import List, Dict


@dataclass
class DonemVerisi:
    adi: str                         # Örnek: "2023", "2024"
    mizan: List[dict]               # mizan_uret() fonksiyonundan gelen liste
    gelir_tablosu: List[dict] = field(default_factory=list)
    bilanco: Dict[str, List[dict]] = field(default_factory=dict)
    oranlar: Dict[str, str] = field(default_factory=dict)
    # Gerekirse ileride eklenebilir:
    # nakit_akim_tablosu: Dict[str, Decimal] = field(default_factory=dict)
