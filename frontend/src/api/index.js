import request from './request'

export const authApi = {
  login: data => request.post('/auth/login', data),
  register: data => request.post('/auth/register', data),
  me: () => request.get('/auth/me')
}

export const userApi = {
  list: params => request.get('/users', { params }),
  create: data => request.post('/users', data),
  update: (id, data) => request.put(`/users/${id}`, data),
  remove: id => request.delete(`/users/${id}`),
  profile: () => request.get('/profile'),
  updateProfile: data => request.put('/profile', data),
  changePassword: data => request.post('/profile/password', data)
}

export const labApi = {
  list: params => request.get('/labs', { params }),
  get: id => request.get(`/labs/${id}`),
  create: data => request.post('/labs', data),
  update: (id, data) => request.put(`/labs/${id}`, data),
  remove: id => request.delete(`/labs/${id}`)
}

export const equipmentApi = {
  list: params => request.get('/equipments', { params }),
  create: data => request.post('/equipments', data),
  update: (id, data) => request.put(`/equipments/${id}`, data),
  remove: id => request.delete(`/equipments/${id}`)
}

export const bookingApi = {
  create: data => request.post('/bookings', data),
  mine: params => request.get('/bookings/mine', { params }),
  all: params => request.get('/bookings', { params }),
  review: (id, data) => request.post(`/bookings/${id}/review`, data),
  cancel: id => request.post(`/bookings/${id}/cancel`),
  remove: id => request.delete(`/bookings/${id}`)
}

export const uploadApi = {
  upload: file => {
    const form = new FormData()
    form.append('file', file)
    return request.post('/upload', form, { headers: { 'Content-Type': 'multipart/form-data' } })
  }
}

export const chatApi = {
  knowledge: () => request.get('/chat/knowledge')
}
