import { createContext, useContext, useEffect, useMemo, useState } from "react";
import { fetchMe, loginUser, registerUser } from "../api/financeApi";
import { setAuthToken } from "../api/client";

const AuthContext = createContext(null);

export const AuthProvider = ({ children }) => {
  const [token, setToken] = useState(() => localStorage.getItem("authToken"));
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(Boolean(token));

  useEffect(() => {
    if (!token) {
      setAuthToken(null);
      setLoading(false);
      return;
    }

    setAuthToken(token);
    fetchMe()
      .then((profile) => {
        setUser(profile);
      })
      .catch(() => {
        setToken(null);
        localStorage.removeItem("authToken");
      })
      .finally(() => setLoading(false));
  }, [token]);

  const login = async (payload) => {
    const data = await loginUser(payload);
    setToken(data.token);
    localStorage.setItem("authToken", data.token);
    setAuthToken(data.token);
    setUser(data.user);
    return data;
  };

  const register = async (payload) => {
    const data = await registerUser(payload);
    setToken(data.token);
    localStorage.setItem("authToken", data.token);
    setAuthToken(data.token);
    setUser(data.user);
    return data;
  };

  const logout = () => {
    setToken(null);
    setUser(null);
    localStorage.removeItem("authToken");
    setAuthToken(null);
  };

  const value = useMemo(
    () => ({ token, user, loading, login, register, logout }),
    [token, user, loading]
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
};

export const useAuth = () => useContext(AuthContext);
