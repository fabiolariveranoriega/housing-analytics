from abc import ABC
import pandas as pd
import numpy as np

class Computations(ABC):
    def __init__(self, data: pd.DataFrame, columns_to_exclude: list, columns_to_encode: dict):
        super().__init__()
        # dict: {column_name: {'unfurnished': 0}}
        
        self.data = self.transform(data, columns_to_exclude, columns_to_encode).fillna(0).to_numpy(dtype=np.float32)
        self.data = self.data / np.linalg.norm(self.data, ord = 2, axis = 1).reshape((-1,1))
        self.columns_to_exclude = columns_to_exclude
        self.columns_to_encode = columns_to_encode
    
    def transform(self, data: pd.DataFrame, columns_to_exclude: list, columns_to_encode: dict):
        data_filtered = data.drop(columns = columns_to_exclude)

        for column, mapping in columns_to_encode.items():
            data_filtered[column] = data_filtered[column].map(mapping)
        
        return data_filtered



    def find_topk(self, query: pd.DataFrame|int, k: int = 25):
        # query: (1, M)
        if isinstance(query, pd.DataFrame):
            query = self.transform(query, self.columns_to_exclude, self.columns_to_encode).to_numpy()
            query = query / np.linalg.norm(query, ord = 2, axis= 1)
        
        else: 
            try: 
                query = self.data[query].reshape(1,-1)
            except Exception as e:
                print(e)

        scores = query @ self.data.T
        scores_partition = np.argpartition(-scores, k-1, axis = 1)[:,:k]
        order = np.argsort(-scores_partition, axis = 1)
        topk_indices = np.take_along_axis(scores_partition, order, axis = 1)
        return topk_indices.reshape((-1,))

    def median_mad(self, column_values: np.ndarray):
        median = np.median(column_values)
        abs_deviations = np.abs(column_values - median)
        mad = np.median(abs_deviations)
        return median, mad
    
    
    def iqr(self, column_values: np.ndarray):
        q1 = np.quantile(column_values, 0.25)
        q3 = np.quantile(column_values, 0.75)
        return q3 - q1
    
    def count_between_a_b(self, column_values: pd.Series, a: float, b:float):
        return column_values[column_values.between(a, b, inclusive='both')].count()
    
    def weighted_sum(self, data:list, weights: list[float]):
        return sum(d * w for d, w in zip(data, weights))

    def normalize(self, value: float, v_min: float = -3.5, v_max: float = 3.5):
        value = np.clip(value, v_min, v_max)
        return (value - v_min) / (v_max - v_min)


class MartComputations(Computations):
    def __init__(self, data: pd.DataFrame, columns_to_exclude: list, columns_to_encode: dict, k:int = 25, delta:float=25,
                 weights:list[float] = [0.5, 0.25, 0.25]):
        super().__init__(data, columns_to_exclude, columns_to_encode)
        self.data_mart = data
        self.k = k
        self.delta = delta
        self.weights = weights
    
    def compute_listings_scores(self):
        self.data_mart['price_efficiency_score'] = np.nan
        self.data_mart['demand_score'] = np.nan
        self.data_mart['price_uncertainty_score'] = np.nan
        self.data_mart['choice_availability_score'] = np.nan
        self.data_mart['negotiation_leverage_score'] = np.nan
        self.data_mart['price_per_sqm'] = np.nan
        self.data_mart['days_listed'] = np.nan

        for idx, query in enumerate(self.data):
            topk_indices = self.find_topk(idx, self.k)
            nearest_listings = self.data_mart.iloc[topk_indices]

            row = self.data_mart.iloc[idx].copy()
            log_row_price = np.log(row['rent_price'])
            row_days_since_listed = (pd.Timestamp("today") - row['date_listed']).days
            row_size = row['size']


            log_nearest_listings_price = np.log(nearest_listings['rent_price'])
            log_price_median, log_price_mad = self.median_mad(log_nearest_listings_price)
            log_price_iqr = self.iqr(log_nearest_listings_price)
            log_price_min, log_price_max = np.min(log_nearest_listings_price), np.max(log_nearest_listings_price)

            days_since_listed = (pd.Timestamp("today") - nearest_listings['date_listed']).dt.days
            days_listed_median, days_listed_mad = self.median_mad(days_since_listed)

            similar_size_count = self.count_between_a_b(nearest_listings['size'], row_size - self.delta, row_size + self.delta)

            row['price_efficiency_score'] = 100 * self.normalize((log_price_median - log_row_price) / (1.4826 * log_price_mad))
            row['demand_score'] = 100 * self.normalize((days_listed_median - row_days_since_listed) / (1.4826 * days_listed_mad))
            row['price_uncertainty_score'] = 100 * (1 - log_price_iqr / (log_price_max - log_price_min))
            row['choice_availability_score'] = 100 * similar_size_count / nearest_listings.shape[0]

            row['negotiation_leverage_score'] = self.weighted_sum(
                [100 - row['demand_score'], row['price_uncertainty_score'], row['choice_availability_score']],
                weights=self.weights
            )
            row['price_per_sqm'] = row['rent_price'] / row_size
            row['days_listed'] = row_days_since_listed


            self.data_mart.iloc[idx] = row.drop(columns=['1-demand_score'])

        return self.data_mart
        
        