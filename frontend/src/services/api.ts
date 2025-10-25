import axios from 'axios';

const API_BASE_URL = 'http://localhost:8000/api';

export const fetchDocument = async (id: string) => {
  const response = await axios.get(`${API_BASE_URL}/documents/${id}/`);
  return response.data;
};

export const fetchDocuments = async () => {
  const response = await axios.get(`${API_BASE_URL}/documents/`);
  return response.data;
};

export const createPin = async (data: any) => {
  const response = await axios.post(`${API_BASE_URL}/pins/`, data);
  return response.data;
};

export const createArea = async (data: any) => {
  const response = await axios.post(`${API_BASE_URL}/areas/`, data);
  return response.data;
};