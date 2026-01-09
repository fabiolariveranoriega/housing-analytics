from abc import ABC
import pandas as pd


class DataValidation(ABC):
    def __init__(self):
        super().__init__()

    @classmethod
    def to_date(cls, text:str):
        return pd.to_datetime(text).date()

    @classmethod
    def to_int(cls, text:str):
        try:
            return int(text)
        except Exception as e:
            return text

    @classmethod
    def to_float(cls, text:str):
        try:
            return float(text)
        except Exception as e:
            return text
        
    @classmethod
    def to_self(cls, text:str) -> str:
        return text
    
class StagingValidation(DataValidation):
    def __init__(self):
        super().__init__()

    @classmethod
    def remove_substrings_from_str(cls, text:str, substrings:list[str]) -> str:
        # USD3,179/month, ["USD", ",", "/month"] -> 3179
        if not isinstance(text, str):
            return text

        for sub in substrings:
            text = text.replace(sub, "")
        return text if text else float('nan')
    
    @classmethod
    def split_str(cls, text:str, delimiter:str=";") -> list[str]:
        text = text.split(delimiter) if isinstance(text, str) else ["Unknown"]
        return [element.strip() for element in set(text)]