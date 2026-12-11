import React from 'react';
import { Navigate, useLocation } from 'react-router-dom';
import { Role } from '../../types';
import { useAuth } from '../../context/AuthContext';

export const ROLE_DEFAULT_ROUTES: Record<Role, string> = {
  arkashine: '/arkashine/overview',
  partner: '/partner/overview',
  principal: '/principal/overview',
  faculty: '/faculty/today',
  student: '/student/journey'
};

interface RoleRouteGuardProps {
  allowedRole: Role;
  children: React.ReactNode;
}

export const RoleRouteGuard: React.FC<RoleRouteGuardProps> = ({ allowedRole, children }) => {
  const { isAuthenticated, currentRole } = useAuth();
  const location = useLocation();

  if (!isAuthenticated) {
    return (
      <Navigate 
        to={`/login?portal=${allowedRole}&redirect=${encodeURIComponent(location.pathname)}`} 
        replace 
      />
    );
  }

  // Enforce strict portal isolation: signed-in users stay inside their own role's pages
  if (currentRole !== allowedRole) {
    return <Navigate to={ROLE_DEFAULT_ROUTES[currentRole]} replace />;
  }

  return <>{children}</>;
};
