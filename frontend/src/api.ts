import axios from 'axios';

const API_BASE = 'http://127.0.0.1:5000/api';

export const getStatus = async () => {
    const response = await axios.get(`${API_BASE}/status`);
    return response.data;
};

export const triggerScan = async () => {
    const response = await axios.post(`${API_BASE}/scan`);
    return response.data;
};

export const getDailyReport = async () => {
    const response = await axios.get(`${API_BASE}/daily-report`);
    return response.data;
};
