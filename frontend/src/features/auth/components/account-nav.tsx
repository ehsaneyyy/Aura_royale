"use client";

import Link from "next/link";

import { Button } from "@/components/ui/button";
import { useCurrentUser, useLogout } from "@/features/auth/api/use-auth";

export function AccountNav() {
  const { data: user } = useCurrentUser();
  const { mutate: logout } = useLogout();

  if (!user) {
    return (
      <div className="flex items-center gap-4 text-sm font-medium text-muted-foreground">
        <Link
          href="/login"
          className="rounded-sm outline-none transition-colors hover:text-foreground focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2"
        >
          Login
        </Link>
        <Link
          href="/register"
          className="rounded-sm outline-none transition-colors hover:text-foreground focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2"
        >
          Register
        </Link>
      </div>
    );
  }

  return (
    <div className="flex items-center gap-4 text-sm font-medium text-muted-foreground">
      <Link
        href="/orders"
        className="rounded-sm outline-none transition-colors hover:text-foreground focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2"
      >
        Orders
      </Link>
      <span className="text-foreground">{user.full_name}</span>
      <Button
        type="button"
        variant="outline"
        size="sm"
        onClick={() => logout()}
      >
        Logout
      </Button>
    </div>
  );
}
