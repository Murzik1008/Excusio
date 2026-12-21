import { Navigate } from 'react-router-dom';
import { useAuth } from './AuthContext';

interface Props {
  children: React.ReactNode;
  requiredRole: 'student' | 'head';
}

export function ProtectedRoute({ children, requiredRole }: Props) {
  const { token, role } = useAuth();
  if (!token || role !== requiredRole) return <Navigate to="/login" replace />;
  return <>{children}</>;
}
