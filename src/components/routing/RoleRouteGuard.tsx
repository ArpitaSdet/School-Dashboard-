import React, { useEffect } from 'react';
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
  const { isAuthenticated, currentRole, switchRole } = useAuth();
  const location = useLocation();

  useEffect(() => {
    if (isAuthenticated && currentRole !== allowedRole) {
      switchRole(allowedRole);
    }
  }, [allowedRole, currentRole, isAuthenticated, switchRole]);

  if (!isAuthenticated) {
    return (
      <Navigate 
        to={`/login?portal=${allowedRole}&redirect=${encodeURIComponent(location.pathname)}`} 
        replace 
      />
    );
  }

  return <>{children}</>;
};
