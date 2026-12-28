"use client";

import {
  createContext,
  useCallback,
  useContext,
  useRef,
  useState,
  type ReactNode,
} from "react";

import { useCurrentUser } from "@/features/auth/api/use-auth";
import {
  AuthDialog,
  type AuthDialogMode,
} from "@/features/auth/components/auth-dialog";
import { getAccessToken } from "@/lib/auth/token-storage";

type AuthGateContextValue = {
  openAuthDialog: (
    mode?: AuthDialogMode,
    onAuthenticated?: () => void,
  ) => void;
  requireAuth: (onAuthenticated?: () => void) => boolean;
};

const AuthGateContext = createContext<AuthGateContextValue | null>(null);

type AuthGateProviderProps = {
  children: ReactNode;
};

export function AuthGateProvider({ children }: AuthGateProviderProps) {
  const { data: user, isPending } = useCurrentUser();
  const [open, setOpen] = useState(false);
  const [mode, setMode] = useState<AuthDialogMode>("register");
  const pendingActionRef = useRef<(() => void) | null>(null);

  const openAuthDialog = useCallback(
    (nextMode: AuthDialogMode = "register", onAuthenticated?: () => void) => {
      pendingActionRef.current = onAuthenticated ?? null;
      setMode(nextMode);
      setOpen(true);
    },
    [],
  );

  const requireAuth = useCallback(
    (onAuthenticated?: () => void) => {
      const hasActiveSession =
        Boolean(user) || (isPending && Boolean(getAccessToken()));
      if (hasActiveSession) {
        onAuthenticated?.();
        return true;
      }
      openAuthDialog("register", onAuthenticated);
      return false;
    },
    [isPending, openAuthDialog, user],
  );

  const handleOpenChange = useCallback((nextOpen: boolean) => {
    setOpen(nextOpen);
    if (!nextOpen) {
      pendingActionRef.current = null;
    }
  }, []);

  const handleAuthenticated = useCallback(() => {
    const pendingAction = pendingActionRef.current;
    pendingActionRef.current = null;
    setOpen(false);
    pendingAction?.();
  }, []);

  return (
    <AuthGateContext.Provider value={{ openAuthDialog, requireAuth }}>
      {children}
      <AuthDialog
        open={open}
        mode={mode}
        onOpenChange={handleOpenChange}
        onModeChange={setMode}
        onAuthenticated={handleAuthenticated}
      />
    </AuthGateContext.Provider>
  );
}

export function useAuthGate(): AuthGateContextValue {
  const context = useContext(AuthGateContext);
  if (!context) {
    throw new Error("useAuthGate must be used within AuthGateProvider");
  }
  return context;
}
