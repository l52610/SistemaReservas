// frontend/src/services/api.js
const API_BASE_URL = 'http://localhost:8000/api';

// Helper para obter token
const getToken = () => localStorage.getItem('access_token');

// Helper para headers
const getHeaders = () => ({
  'Content-Type': 'application/json',
  'Authorization': `Bearer ${getToken()}`
});

// API Service completa
const api = {
  // ==================== AUTH ====================
  login: async (email, password) => {
    try {
      const response = await fetch(`${API_BASE_URL}/users/login/`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ email, password })
      });

      const data = await response.json();

      if (response.ok && data.access) {
        localStorage.setItem('access_token', data.access);
        localStorage.setItem('refresh_token', data.refresh);
        localStorage.setItem('user', JSON.stringify(data.user));
        return { success: true, access: data.access, user: data.user };
      } else {
        return { success: false, error: data.error || 'Login failed' };
      }
    } catch (error) {
      console.error('Login error:', error);
      return { success: false, error: 'Connection error' };
    }
  },

  googleLogin: async (credential, role) => {
    try {
      const response = await fetch(`${API_BASE_URL}/users/google-login/`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ credential, role })
      });

      const data = await response.json();

      if (response.ok && data.access) {
        localStorage.setItem('access_token', data.access);
        localStorage.setItem('refresh_token', data.refresh);
        localStorage.setItem('user', JSON.stringify(data.user));
        return { success: true, access: data.access, user: data.user };
      }

      return { success: false, error: data.error || 'Google login failed' };
    } catch (error) {
      console.error('Google login error:', error);
      return { success: false, error: 'Connection error' };
    }
  },

  logout: () => {
    localStorage.removeItem('access_token');
    localStorage.removeItem('refresh_token');
    localStorage.removeItem('user');
  },

  refreshToken: async () => {
    const refresh = localStorage.getItem('refresh_token');
    if (!refresh) return null;

    try {
      const response = await fetch(`${API_BASE_URL}/token/refresh/`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ refresh })
      });

      const data = await response.json();
      if (response.ok && data.access) {
        localStorage.setItem('access_token', data.access);
        return data.access;
      }
      return null;
    } catch (error) {
      console.error('Token refresh error:', error);
      return null;
    }
  },

  getCurrentUser: () => {
    const user = localStorage.getItem('user');
    return user ? JSON.parse(user) : null;
  },

  // ==================== USERS ====================
  getUsers: async () => {
    const response = await fetch(`${API_BASE_URL}/users/`, {
      headers: getHeaders()
    });
    return response.json();
  },

  getUser: async (id) => {
    const response = await fetch(`${API_BASE_URL}/users/${id}/`, {
      headers: getHeaders()
    });
    return response.json();
  },

  updateUser: async (id, data) => {
    const response = await fetch(`${API_BASE_URL}/users/${id}/`, {
      method: 'PATCH',
      headers: getHeaders(),
      body: JSON.stringify(data)
    });
    return response.json();
  },

  deleteUser: async (id) => {
    const response = await fetch(`${API_BASE_URL}/users/${id}/`, {
      method: 'DELETE',
      headers: getHeaders()
    });
    return response.ok;
  },

  getRoles: async () => {
    const response = await fetch(`${API_BASE_URL}/users/roles/`, {
      headers: getHeaders()
    });
    return response.json();
  },

  changePassword: async (oldPassword, newPassword) => {
    const response = await fetch(`${API_BASE_URL}/users/change_password/`, {
      method: 'POST',
      headers: getHeaders(),
      body: JSON.stringify({ old_password: oldPassword, new_password: newPassword })
    });
    return response.json();
  },

  // ==================== BUILDINGS ====================
  getBuildings: async () => {
    const response = await fetch(`${API_BASE_URL}/buildings/`, {
      headers: getHeaders()
    });
    return response.json();
  },

  getBuilding: async (id) => {
    const response = await fetch(`${API_BASE_URL}/buildings/${id}/`, {
      headers: getHeaders()
    });
    return response.json();
  },

  createBuilding: async (data) => {
    const response = await fetch(`${API_BASE_URL}/buildings/`, {
      method: 'POST',
      headers: getHeaders(),
      body: JSON.stringify(data)
    });
    return response.json();
  },

  updateBuilding: async (id, data) => {
    const response = await fetch(`${API_BASE_URL}/buildings/${id}/`, {
      method: 'PUT',
      headers: getHeaders(),
      body: JSON.stringify(data)
    });
    return response.json();
  },

  deleteBuilding: async (id) => {
    const response = await fetch(`${API_BASE_URL}/buildings/${id}/`, {
      method: 'DELETE',
      headers: getHeaders()
    });
    return response.ok;
  },

  // ==================== EQUIPMENT ====================
  getEquipment: async () => {
    const response = await fetch(`${API_BASE_URL}/equipment/`, {
      headers: getHeaders()
    });
    return response.json();
  },

  getEquipmentItem: async (id) => {
    const response = await fetch(`${API_BASE_URL}/equipment/${id}/`, {
      headers: getHeaders()
    });
    return response.json();
  },

  createEquipment: async (data) => {
    const response = await fetch(`${API_BASE_URL}/equipment/`, {
      method: 'POST',
      headers: getHeaders(),
      body: JSON.stringify(data)
    });
    return response.json();
  },

  updateEquipment: async (id, data) => {
    const response = await fetch(`${API_BASE_URL}/equipment/${id}/`, {
      method: 'PUT',
      headers: getHeaders(),
      body: JSON.stringify(data)
    });
    return response.json();
  },

  deleteEquipment: async (id) => {
    const response = await fetch(`${API_BASE_URL}/equipment/${id}/`, {
      method: 'DELETE',
      headers: getHeaders()
    });
    return response.ok;
  },

  // ==================== ROOMS ====================
  getRooms: async (filters = {}) => {
    const params = new URLSearchParams(filters).toString();
    const url = params ? `${API_BASE_URL}/rooms/?${params}` : `${API_BASE_URL}/rooms/`;
    const response = await fetch(url, {
      headers: getHeaders()
    });
    return response.json();
  },

  getRoom: async (id) => {
    const response = await fetch(`${API_BASE_URL}/rooms/${id}/`, {
      headers: getHeaders()
    });
    return response.json();
  },

  getRoomAvailability: async (roomId, date, startTime = null, endTime = null) => {
    let url = `${API_BASE_URL}/rooms/${roomId}/availability/?date=${date}`;
    if (startTime) url += `&start_time=${startTime}`;
    if (endTime) url += `&end_time=${endTime}`;

    const response = await fetch(url, {
      headers: getHeaders()
    });
    return response.json();
  },

  createRoom: async (data) => {
    const response = await fetch(`${API_BASE_URL}/rooms/`, {
      method: 'POST',
      headers: getHeaders(),
      body: JSON.stringify(data)
    });
    return response.json();
  },

  updateRoom: async (id, data) => {
    const response = await fetch(`${API_BASE_URL}/rooms/${id}/`, {
      method: 'PUT',
      headers: getHeaders(),
      body: JSON.stringify(data)
    });
    return response.json();
  },

  deleteRoom: async (id) => {
    const response = await fetch(`${API_BASE_URL}/rooms/${id}/`, {
      method: 'DELETE',
      headers: getHeaders()
    });
    return response.ok;
  },

  // ==================== RESERVATIONS ====================
  getReservations: async (params = {}) => {
    const queryParams = new URLSearchParams(params).toString();
    const url = queryParams ? `${API_BASE_URL}/reservations/?${queryParams}` : `${API_BASE_URL}/reservations/`;
    const response = await fetch(url, {
      headers: getHeaders()
    });
    return response.json();
  },

  getReservation: async (id) => {
    const response = await fetch(`${API_BASE_URL}/reservations/${id}/`, {
      headers: getHeaders()
    });
    return response.json();
  },

  getUserReservations: async () => {
    const response = await fetch(`${API_BASE_URL}/reservations/my_reservations/`, {
      headers: getHeaders()
    });
    return response.json();
  },

  createReservation: async (data) => {
    const response = await fetch(`${API_BASE_URL}/reservations/`, {
      method: 'POST',
      headers: getHeaders(),
      body: JSON.stringify(data)
    });
    return response.json();
  },

  updateReservation: async (id, data) => {
    const response = await fetch(`${API_BASE_URL}/reservations/${id}/`, {
      method: 'PUT',
      headers: getHeaders(),
      body: JSON.stringify(data)
    });
    return response.json();
  },

  cancelReservation: async (id) => {
    const response = await fetch(`${API_BASE_URL}/reservations/${id}/cancel/`, {
      method: 'POST',
      headers: getHeaders()
    });
    return response.json();
  },

  approveReservation: async (id) => {
    const response = await fetch(`${API_BASE_URL}/reservations/${id}/approve/`, {
      method: 'POST',
      headers: getHeaders()
    });
    return response.json();
  },

  rejectReservation: async (id, reason) => {
    const response = await fetch(`${API_BASE_URL}/reservations/${id}/reject/`, {
      method: 'POST',
      headers: getHeaders(),
      body: JSON.stringify({ reason })
    });
    return response.json();
  },

  // ==================== WAITLIST ====================
  getWaitlistEntries: async (reservationId) => {
    const response = await fetch(`${API_BASE_URL}/waitlist/?reservation=${reservationId}`, {
      headers: getHeaders()
    });
    return response.json();
  },

  addToWaitlist: async (reservationId) => {
    const response = await fetch(`${API_BASE_URL}/waitlist/`, {
      method: 'POST',
      headers: getHeaders(),
      body: JSON.stringify({ reservation: reservationId })
    });
    return response.json();
  },

  acceptWaitlistOffer: async (entryId) => {
    const response = await fetch(`${API_BASE_URL}/waitlist/${entryId}/accept/`, {
      method: 'POST',
      headers: getHeaders()
    });
    return response.json();
  },

  // ==================== NOTIFICATIONS ====================
  getNotifications: async () => {
    const response = await fetch(`${API_BASE_URL}/notifications/`, {
      headers: getHeaders()
    });
    return response.json();
  },

  markNotificationAsRead: async (id) => {
    const response = await fetch(`${API_BASE_URL}/notifications/${id}/read/`, {
      method: 'POST',
      headers: getHeaders()
    });
    return response.json();
  },

  markAllNotificationsAsRead: async () => {
    const response = await fetch(`${API_BASE_URL}/notifications/mark_all_read/`, {
      method: 'POST',
      headers: getHeaders()
    });
    return response.json();
  },

  // ==================== STATISTICS ====================
  getDashboardStats: async () => {
    const response = await fetch(`${API_BASE_URL}/dashboard/stats/`, {
      headers: getHeaders()
    });
    return response.json();
  },

  getRoomUsageStats: async (roomId, startDate, endDate) => {
    const response = await fetch(
      `${API_BASE_URL}/rooms/${roomId}/stats/?start_date=${startDate}&end_date=${endDate}`,
      { headers: getHeaders() }
    );
    return response.json();
  }
};

export default api;
