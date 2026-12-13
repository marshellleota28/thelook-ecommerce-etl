
import axios from 'axios'

const api = axios.create({
  baseURL: 'http://localhost:8081/api',
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 30000,
})

export const getKPI = async () => {
  const response = await api.get('/kpi')
  return response.data
}

export const getMonthlySales = async () => {
  const response = await api.get('/sales/monthly')
  return response.data
}
export const getSalesSummary = async () => {
  const response = await api.get('/sales/summary')
  return response.data
}

export const getCategories = async () => {
  const response = await api.get('/products/categories')
  return response.data
}

export const getOrderStatus = async () => {
  const response = await api.get('/orders/status')
  return response.data
}

export default api
