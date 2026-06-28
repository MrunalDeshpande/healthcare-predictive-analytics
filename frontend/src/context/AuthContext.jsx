import React, { createContext, useContext, useState, useEffect, useCallback } from 'react';
import axios from 'axios';
import toast from 'react-hot-toast';

const AuthContext = createContext(null);

export const useAuth = () => {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error('useAuth must be used inside AuthProvider');
  return ctx;
};

// Configure axios base URL
const api = axios.create({ baseURL: '/api' });

export const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(null);
  const [token, setToken] = useState(() => localStorage.getItem('hpa_token'));
  const [loading, setLoading] = useState(true);

  // Attach token to all axios requests
  useEffect(() => {
    if (token) {
      api.defaults.headers.common['Authorization'] = `Bearer ${token}`;
    } else {
      delete api.defaults.headers.common['Authorization'];
    }
  }, [token]);

  // Load user profile on mount or token change
  const loadUser = useCallback(async () => {
    if (!token) { setLoading(false); return; }
    try {
      const res = await api.get('/auth/me');
      if (res.data.success) setUser(res.data.user);
      else logout();
    } catch {
      logout();
    } finally {
      setLoading(false);
    }
  }, [token]);

  useEffect(() => { loadUser(); }, [loadUser]);

  const login = async (identifier, password) => {
    const res = await api.post('/auth/login', { identifier, password });
    if (res.data.success) {
      const t = res.data.token;
      localStorage.setItem('hpa_token', t);
      setToken(t);
      setUser(res.data.user);
      api.defaults.headers.common['Authorization'] = `Bearer ${t}`;
      toast.success(`Welcome back, ${res.data.user.full_name || res.data.user.username}!`);
      return { success: true };
    }
    return { success: false, message: res.data.message };
  };

  const register = async (data) => {
    const res = await api.post('/auth/register', data);
    if (res.data.success) {
      const t = res.data.token;
      localStorage.setItem('hpa_token', t);
      setToken(t);
      setUser(res.data.user);
      api.defaults.headers.common['Authorization'] = `Bearer ${t}`;
      toast.success('Account created successfully!');
      return { success: true };
    }
    return { success: false, message: res.data.message };
  };

  const logout = () => {
    localStorage.removeItem('hpa_token');
    setToken(null);
    setUser(null);
    delete api.defaults.headers.common['Authorization'];
  };

  const updateProfile = async (data) => {
    const res = await api.put('/auth/update', data);
    if (res.data.success) {
      setUser(res.data.user);
      toast.success('Profile updated successfully!');
      return { success: true };
    }
    return { success: false, message: res.data.message };
  };

  return (
    <AuthContext.Provider value={{ user, token, loading, login, register, logout, updateProfile, api }}>
      {children}
    </AuthContext.Provider>
  );
};

export { api };
