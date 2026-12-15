import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { ChevronDown, LogOut } from 'lucide-react';
import { useAuth } from '../../auth/AuthContext';
import styles from './Header.module.css';

export function Header() {
  const { name, logout } = useAuth();
  const [open, setOpen] = useState(false);
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  return (
    <header className={styles.header}>
      <div className={styles.logo}>Excusio</div>
      <div className={styles.userMenu}>
        <button className={styles.userButton} onClick={() => setOpen(!open)}>
          <span>{name || 'Пользователь'}</span>
          <ChevronDown size={16} />
        </button>
        {open && (
          <div className={styles.dropdown}>
            <button className={styles.logoutBtn} onClick={handleLogout}>
              <LogOut size={16} /> Выйти
            </button>
          </div>
        )}
      </div>
    </header>
  );
}
