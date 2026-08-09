"""
PERSEUS 血糖预测系统 v2.0
基于混合模型的3个月血糖预测
"""

import numpy as np
import pandas as pd
from typing import Dict, Tuple, Optional
from dataclasses import dataclass
import warnings
warnings.filterwarnings('ignore')

# ============ 数据类定义 ============
@dataclass
class GlucoseData:
    """血糖数据结构"""
    timestamp: np.ndarray
    glucose: np.ndarray
    diet: Optional[np.ndarray] = None
    exercise: Optional[np.ndarray] = None
    sleep: Optional[np.ndarray] = None
    stress: Optional[np.ndarray] = None

@dataclass
class PredictionResult:
    """预测结果"""
    predicted_glucose: np.ndarray
    lower_bound: np.ndarray
    upper_bound: np.ndarray
    confidence: float
    risk_level: str


# ============ 1. 贝叶斯结构时间序列 ============
class BayesianStructureTimeSeries:
    """简化版贝叶斯结构时间序列"""
    def __init__(self):
        self.alpha = 0.1
        self.beta = 0.05
        self.gamma = 0.03
        
    def fit(self, data: GlucoseData):
        self.historical = data.glucose
        self.n = len(data.glucose)
        self.trend = self._extract_trend(data.glucose)
        self.seasonal = self._extract_seasonal(data.glucose)
        
        if data.diet is not None:
            self.diet_coef = np.corrcoef(data.diet, data.glucose)[0, 1] * 0.5
        else:
            self.diet_coef = 0
            
        if data.exercise is not None:
            self.exercise_coef = -np.corrcoef(data.exercise, data.glucose)[0, 1] * 0.3
        else:
            self.exercise_coef = 0
    
    def predict(self, days: int = 90) -> Tuple[np.ndarray, np.ndarray]:
        trend_future = self.trend[-1] + np.cumsum(np.random.normal(0, 0.5, days))
        seasonal_pattern = self.seasonal[-7:]
        seasonal_future = np.tile(seasonal_pattern, int(np.ceil(days/7)))[:days]
        predicted = trend_future + seasonal_future
        uncertainty = np.std(self.historical) * 0.3
        return predicted, uncertainty

    def _extract_trend(self, data):
        window = min(30, len(data))
        return pd.Series(data).rolling(window, center=True).mean().fillna(data).values
    
    def _extract_seasonal(self, data):
        trend = self._extract_trend(data)
        return data - trend


# ============ 2. 简化的LSTM ============
class SimpleLSTM:
    """简化版LSTM预测器"""
    def __init__(self, input_size=30, hidden_size=64):
        self.input_size = input_size
        self.hidden_size = hidden_size
        
    def fit(self, data: GlucoseData):
        self.data = data.glucose
        self.n = len(data.glucose)
        self.mean = np.mean(data.glucose)
        self.std = np.std(data.glucose) + 1e-6
        self.normalized = (data.glucose - self.mean) / self.std
        
    def predict(self, days: int = 90) -> Tuple[np.ndarray, np.ndarray]:
        last_30 = self.normalized[-self.input_size:]
        predictions = []
        current = last_30.copy()
        
        for _ in range(days):
            next_val = np.mean(current) + np.random.normal(0, 0.1)
            predictions.append(next_val)
            current = np.roll(current, -1)
            current[-1] = next_val
        
        predictions = np.array(predictions) * self.std + self.mean
        uncertainty = self.std * 0.4
        return predictions, uncertainty


# ============ 3. 高斯过程（简化版） ============
class SimpleGaussianProcess:
    """简化的高斯过程"""
    def __init__(self):
        self.length_scale = 7.0
        self.signal_variance = 1.0
        self.noise_variance = 0.1
        
    def fit(self, data: GlucoseData):
        self.X = np.arange(len(data.glucose)).reshape(-1, 1)
        self.y = data.glucose.reshape(-1, 1)
        self.K = self._rbf_kernel(self.X, self.X)
        self.K += self.noise_variance * np.eye(len(self.X))
        self.K_inv = np.linalg.inv(self.K)
        
    def predict(self, days: int = 90) -> Tuple[np.ndarray, np.ndarray]:
        X_pred = np.arange(len(self.X) + days).reshape(-1, 1)
        X_train = self.X
        K_s = self._rbf_kernel(X_train, X_pred)
        K_ss = self._rbf_kernel(X_pred, X_pred)
        mu = K_s.T @ self.K_inv @ self.y
        mu = mu.flatten()
        sigma = np.diag(K_ss - K_s.T @ self.K_inv @ K_s)
        sigma = np.sqrt(np.maximum(sigma, 0))
        return mu[-days:], sigma[-days:]
    
    def _rbf_kernel(self, X1, X2):
        sq_dist = np.sum(X1**2, 1).reshape(-1, 1) + np.sum(X2**2, 1) - 2 * X1 @ X2.T
        return self.signal_variance * np.exp(-sq_dist / (2 * self.length_scale**2))


# ============ 4. 卡尔曼滤波器 ============
class KalmanFilter:
    """简化的卡尔曼滤波器"""
    def __init__(self):
        self.A = 1.0
        self.H = 1.0
        self.Q = 0.1
        self.R = 0.5
        self.x = 0.0
        self.P = 1.0
        
    def update(self, measurement):
        x_pred = self.A * self.x
        P_pred = self.A * self.P * self.A + self.Q
        K = P_pred * self.H / (self.H * P_pred * self.H + self.R)
        self.x = x_pred + K * (measurement - self.H * x_pred)
        self.P = (1 - K * self.H) * P_pred
        return self.x, np.sqrt(self.P)


# ============ 5. 集成预测器 ============
class EnsemblePredictor:
    """集成多个模型的预测器"""
    def __init__(self):
        self.bsts = BayesianStructureTimeSeries()
        self.lstm = SimpleLSTM()
        self.gp = SimpleGaussianProcess()
        self.kf = KalmanFilter()
        self.weights = {'bsts': 0.35, 'lstm': 0.30, 'gp': 0.20, 'kf': 0.15}
        self.fitted = False
        
    def fit(self, data: GlucoseData):
        if len(data.glucose) < 30:
            raise ValueError("需要至少30天数据")
        self.bsts.fit(data)
        self.lstm.fit(data)
        self.gp.fit(data)
        self.kf.x = data.glucose[-1]
        self.kf.P = np.var(data.glucose[-30:]) if len(data.glucose) >= 30 else 1.0
        self.fitted = True
        self.historical = data
        
    def predict(self, days: int = 90) -> PredictionResult:
        if not self.fitted:
            raise ValueError("请先调用fit()训练模型")
        
        bsts_pred, bsts_unc = self.bsts.predict(days)
        lstm_pred, lstm_unc = self.lstm.predict(days)
        gp_pred, gp_unc = self.gp.predict(days)
        
        kf_predictions = []
        current = self.kf.x
        for _ in range(days):
            current, _ = self.kf.update(current)
            kf_predictions.append(current)
        kf_pred = np.array(kf_predictions)
        
        final_pred = (
            self.weights['bsts'] * bsts_pred +
            self.weights['lstm'] * lstm_pred +
            self.weights['gp'] * gp_pred +
            self.weights['kf'] * kf_pred
        )
        
        combined_uncertainty = np.sqrt(
            self.weights['bsts']**2 * bsts_unc**2 +
            self.weights['lstm']**2 * lstm_unc**2 +
            self.weights['gp']**2 * gp_unc**2
        )
        
        lower_bound = final_pred - 1.96 * combined_uncertainty
        upper_bound = final_pred + 1.96 * combined_uncertainty
        risk_level = self._assess_risk(final_pred)
        
        return PredictionResult(
            predicted_glucose=final_pred,
            lower_bound=lower_bound,
            upper_bound=upper_bound,
            confidence=0.95,
            risk_level=risk_level
        )
    
    def _assess_risk(self, pred) -> str:
        future_30 = pred[:30]
        mean_future = np.mean(future_30)
        if mean_future < 70 or mean_future > 180:
            return 'high'
        elif mean_future < 90 or mean_future > 160:
            return 'medium'
        else:
            return 'low'


# ============ 6. 主预测器接口 ============
class PERSEUSPredictor:
    """PERSEUS系统预测接口"""
    def __init__(self):
        self.model = EnsemblePredictor()
        self.is_trained = False
        
    def train(self, cgm_data: np.ndarray,
              diet_data: Optional[np.ndarray] = None,
              exercise_data: Optional[np.ndarray] = None,
              sleep_data: Optional[np.ndarray] = None,
              stress_data: Optional[np.ndarray] = None):
        data = GlucoseData(
            timestamp=np.arange(len(cgm_data)),
            glucose=cgm_data,
            diet=diet_data,
            exercise=exercise_data,
            sleep=sleep_data,
            stress=stress_data
        )
        self.model.fit(data)
        self.is_trained = True
        
    def predict_3months(self) -> Dict:
        if not self.is_trained:
            raise ValueError("请先调用train()训练模型")
        result = self.model.predict(days=90)
        return {
            'prediction': result.predicted_glucose.tolist(),
            'lower_bound': result.lower_bound.tolist(),
            'upper_bound': result.upper_bound.tolist(),
            'confidence': result.confidence,
            'risk_level': result.risk_level,
            'summary': self._generate_summary(result)
        }
    
    def _generate_summary(self, result: PredictionResult) -> Dict:
        pred = result.predicted_glucose
        return {
            'mean': float(np.mean(pred)),
            'min': float(np.min(pred)),
            'max': float(np.max(pred)),
            'std': float(np.std(pred)),
            'trend': '上升' if pred[-1] > pred[0] else '下降' if pred[-1] < pred[0] else '稳定',
            'days_above_180': int(np.sum(pred > 180)),
            'days_below_70': int(np.sum(pred < 70))
        }
