import { useState } from 'react';

const STORAGE_KEY = 'khetmitra-admin-token';

export function useAdminToken() {
  const [token, setTokenState] = useState(
    () => window.sessionStorage.getItem(STORAGE_KEY) ?? '',
  );

  const setToken = (value: string) => {
    setTokenState(value);
    if (value) window.sessionStorage.setItem(STORAGE_KEY, value);
    else window.sessionStorage.removeItem(STORAGE_KEY);
  };

  return { token, setToken };
}
