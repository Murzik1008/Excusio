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
  const [identifier, setIdentifier] = useState(''); // логин или email
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const { login: authLogin } = useAuth();
  const navigate = useNavigate();

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault();
    setError('');
    setLoading(true);
    try {
      const endpoint = role === 'student' ? '/auth/login_student' : '/auth/login_head';
      const payload = role === 'student'
        ? { email: identifier, password }
        : { login: identifier, password };

      const res = await fetchApi<TokenResponse>(endpoint, {
        method: 'POST',
        body: JSON.stringify(payload),
      });

      const jwtPayload = JSON.parse(
        atob(res.access_token.split('.')[1].replace(/-/g, '+').replace(/_/g, '/'))
      );
      const name = jwtPayload.name || jwtPayload.sub || identifier;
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
        <form onSubmit={handleSubmit} className={styles.form}>
          <Input
            label={role === 'student' ? 'Email' : 'Логин'}
            id="identifier"
            type={role === 'student' ? 'email' : 'text'}
            value={identifier}
            onChange={e => setIdentifier(e.target.value)}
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
