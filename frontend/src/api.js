import axios from 'axios'

const baseURL = import.meta.env.VITE_API_URL
if (!baseURL) {
  throw new Error('VITE_API_URL is not set: copy .env.example to .env or pass it to the build')
}

export const http = axios.create({ baseURL })

export function errorMessage(error) {
  return error.response?.data?.detail ?? error.message
}
