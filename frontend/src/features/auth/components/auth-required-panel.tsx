"use client";

import { useEffect } from "react";
import { useRouter } from "next/navigation";

import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { useCurrentUser } from "@/features/auth/api/use-auth";
import { useAuthGate } from "@/features/auth/components/auth-gate-provider";

type AuthRequiredPanelProps = {
  title: string;
  description: string;
  redirectTo: string;
};

export function AuthRequiredPanel({
  title,
  description,
  redirectTo,
}: AuthRequiredPanelProps) {
  const router = useRouter();
  const { data: user, isPending } = useCurrentUser();
  const { openAuthDialog } = useAuthGate();

  useEffect(() => {
    if (!isPending && !user) {
      openAuthDialog("register", () => router.replace(redirectTo));
    }
  }, [isPending, user, openAuthDialog, redirectTo, router]);

  if (isPending) {
    return (
      <main className="mx-auto flex w-full max-w-4xl flex-1 flex-col gap-8 px-6 py-16">
        <h1 className="font-serif text-4xl font-semibold text-foreground">
          {title}
        </h1>
        <p className="text-sm text-muted-foreground">
          Checking your session...
        </p>
      </main>
    );
  }

  return (
    <main className="mx-auto flex w-full max-w-4xl flex-1 flex-col gap-8 px-6 py-16">
      <div className="max-w-2xl space-y-2">
        <p className="text-xs font-semibold uppercase tracking-[0.3em] text-primary">
          Aura Royale
        </p>
        <h1 className="font-serif text-4xl font-semibold leading-tight text-foreground sm:text-5xl">
          {title}
        </h1>
      </div>
      <Card className="max-w-xl border border-border/70 shadow-sm">
        <CardContent className="flex flex-col items-start gap-4 py-8">
          <p className="text-base leading-7 text-muted-foreground">
            {description}
          </p>
          <div className="flex flex-wrap gap-3">
            <Button
              type="button"
              onClick={() =>
                openAuthDialog("register", () => router.replace(redirectTo))
              }
            >
              Create an account
            </Button>
            <Button
              type="button"
              variant="outline"
              onClick={() =>
                openAuthDialog("login", () => router.replace(redirectTo))
              }
            >
              Sign in
            </Button>
          </div>
        </CardContent>
      </Card>
    </main>
  );
}
