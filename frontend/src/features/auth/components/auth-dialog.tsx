"use client";

import { useState } from "react";
import axios from "axios";

import { Button } from "@/components/ui/button";
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { useLogin, useRegister } from "@/features/auth/api/use-auth";
import { getApiErrorMessage } from "@/lib/api/errors";

export type AuthDialogMode = "register" | "login";

type AuthDialogProps = {
  open: boolean;
  mode: AuthDialogMode;
  onOpenChange: (open: boolean) => void;
  onModeChange: (mode: AuthDialogMode) => void;
  onAuthenticated: () => void;
};

export function AuthDialog({
  open,
  mode,
  onOpenChange,
  onModeChange,
  onAuthenticated,
}: AuthDialogProps) {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [fullName, setFullName] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const loginMutation = useLogin();
  const registerMutation = useRegister();
  const isRegisterMode = mode === "register";

  async function handleSubmit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError(null);
    setIsSubmitting(true);
    try {
      if (isRegisterMode) {
        await registerMutation.mutateAsync({
          email,
          password,
          full_name: fullName,
        });
      } else {
        await loginMutation.mutateAsync({ email, password });
      }
      setPassword("");
      onAuthenticated();
    } catch (mutationError) {
      if (
        isRegisterMode &&
        axios.isAxiosError(mutationError) &&
        mutationError.response?.status === 409
      ) {
        onModeChange("login");
        setError(
          "This email is already registered. Enter your password to sign in.",
        );
        return;
      }
      setError(
        getApiErrorMessage(
          mutationError,
          isRegisterMode
            ? "Could not create your account. Please try again."
            : "Invalid email or password.",
        ),
      );
    } finally {
      setIsSubmitting(false);
    }
  }

  function handleModeChange(nextMode: AuthDialogMode) {
    setError(null);
    onModeChange(nextMode);
  }

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent>
        <DialogHeader>
          <p className="text-xs font-semibold uppercase tracking-[0.28em] text-primary">
            {isRegisterMode ? "Join Aura Royale" : "Welcome back"}
          </p>
          <DialogTitle>
            {isRegisterMode ? "Create your account" : "Sign in to continue"}
          </DialogTitle>
          <DialogDescription>
            {isRegisterMode
              ? "Create an account to add fragrances to your bag and check out."
              : "Sign in to add fragrances to your bag and complete your order."}
          </DialogDescription>
        </DialogHeader>
        <form className="space-y-4" onSubmit={handleSubmit}>
          {isRegisterMode ? (
            <div className="space-y-2">
              <Label htmlFor="auth-full-name">Full name</Label>
              <Input
                id="auth-full-name"
                type="text"
                required
                minLength={2}
                maxLength={120}
                autoComplete="name"
                value={fullName}
                onChange={(event) => setFullName(event.target.value)}
              />
            </div>
          ) : null}
          <div className="space-y-2">
            <Label htmlFor="auth-email">Email</Label>
            <Input
              id="auth-email"
              type="email"
              required
              autoComplete="email"
              value={email}
              onChange={(event) => setEmail(event.target.value)}
            />
          </div>
          <div className="space-y-2">
            <Label htmlFor="auth-password">Password</Label>
            <Input
              id="auth-password"
              type="password"
              required
              minLength={isRegisterMode ? 8 : undefined}
              maxLength={128}
              autoComplete={isRegisterMode ? "new-password" : "current-password"}
              value={password}
              onChange={(event) => setPassword(event.target.value)}
            />
            {isRegisterMode ? (
              <p className="text-xs text-muted-foreground">
                Use at least 8 characters.
              </p>
            ) : null}
          </div>
          {error ? (
            <p className="rounded-lg border border-destructive/25 bg-destructive/5 px-3 py-2 text-sm text-destructive">
              {error}
            </p>
          ) : null}
          <Button type="submit" className="h-10 w-full" disabled={isSubmitting}>
            {isSubmitting
              ? isRegisterMode
                ? "Creating account..."
                : "Signing in..."
              : isRegisterMode
                ? "Create account"
                : "Sign in"}
          </Button>
        </form>
        <p className="text-center text-sm text-muted-foreground">
          {isRegisterMode
            ? "Already have an account?"
            : "New to Aura Royale?"}{" "}
          <button
            type="button"
            className="rounded-sm font-medium text-primary outline-none underline-offset-4 hover:underline focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2"
            onClick={() =>
              handleModeChange(isRegisterMode ? "login" : "register")
            }
          >
            {isRegisterMode ? "Sign in" : "Create an account"}
          </button>
        </p>
      </DialogContent>
    </Dialog>
  );
}
