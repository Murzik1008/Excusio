import { useState, type FormEvent } from 'react';
import { useNavigate } from 'react-router-dom';
import { ToggleSwitch } from '../components/ui/ToggleSwitch';
import { Input } from '../components/ui/Input';
import { Button } from '../components/ui/Button';
import { fetchApi } from '../api/client';
import { useAuth } from '../auth/AuthContext';
import type { TokenResponse } from '../types/api';
import styles from './LoginPage.module.css';

export function LoginPage() {
  const [role, setRole] = useState<'student' | 'head'>('student');
  const [login, setLogin] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const { login: authLogin } = useAuth();
  const navigate = useNavigate();

  const handleSubmit = async (e: FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    e.stopPropagation();

    // Проверка по конкретным полям
    if (!login.trim()) {
      setError('Введите логин');
      return;
    }
    if (!password.trim()) {
      setError('Введите пароль');
      return;
    }

    setError('');
    setLoading(true);

    try {
      const endpoint = role === 'student' ? '/auth/login_student' : '/auth/login_head';

      const res = await fetchApi<TokenResponse>(endpoint, {
        method: 'POST',
        body: JSON.stringify({ login, password }),
      });

      const jwtPayload = JSON.parse(
        atob(res.access_token.split('.')[1].replace(/-/g, '+').replace(/_/g, '/'))
      );
      const name = jwtPayload.name || jwtPayload.sub || login;
      authLogin(res.access_token, role, name);
      navigate(role === 'student' ? '/student' : '/head');
    } catch (err: unknown) {
      const message = err instanceof Error ? err.message : 'Ошибка входа';
      setError(message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className={styles.page}>
      <div className={styles.card}>
        <h1 className={styles.title}>Excusio</h1>
        <p className={styles.subtitle}>Система объяснительных</p>
        <ToggleSwitch value={role} onChange={setRole} />
        <form onSubmit={handleSubmit} className={styles.form} noValidate>
          <Input
            label="Логин"
            id="login"
            type="text"
            value={login}
            onChange={e => setLogin(e.target.value)}
            required
          />
          <Input
            label="Пароль"
            id="password"
            type="password"
            value={password}
            onChange={e => setPassword(e.target.value)}
            required
          />
          {error && <div className={styles.error}>{error}</div>}
          <Button type="submit" fullWidth disabled={loading}>
            {loading ? 'Вход...' : 'Войти'}
          </Button>
        </form>
      </div>
    </div>
  );
}
