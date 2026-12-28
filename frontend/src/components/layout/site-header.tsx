import Link from "next/link";

import { ThemeToggle } from "@/components/layout/theme-toggle";
import { AccountNav } from "@/features/auth/components/account-nav";
import { CartLink } from "@/features/cart/components/cart-link";

const navigationItems = [
  { href: "/products", label: "All fragrances" },
  { href: "/products?type=car-perfume", label: "Car Perfumes" },
  { href: "/products?type=attar-oil", label: "Attar Oils" },
  { href: "/products?type=body-spray", label: "Body Sprays" },
];

export function SiteHeader() {
  return (
    <header className="sticky top-0 z-40 border-b border-border/70 bg-background/90 backdrop-blur">
      <div className="mx-auto flex w-full max-w-6xl flex-col gap-3 px-6 py-4 md:flex-row md:items-center md:justify-between md:gap-6">
        <Link
          href="/"
          className="w-fit rounded-sm outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2"
        >
          <span className="block font-serif text-2xl font-semibold tracking-wide text-foreground">
            Aura Royale
          </span>
          <span className="block text-[0.65rem] font-medium uppercase tracking-[0.3em] text-muted-foreground">
            Fine Fragrance
          </span>
        </Link>
        <nav
          aria-label="Primary"
          className="flex w-full items-center gap-3.5 overflow-x-auto text-[0.8125rem] font-medium text-muted-foreground [scrollbar-width:none] [&::-webkit-scrollbar]:hidden sm:gap-5 sm:text-sm md:w-auto"
        >
          {navigationItems.map((item) => (
            <Link
              key={item.href}
              href={item.href}
              className="whitespace-nowrap rounded-sm outline-none transition-colors hover:text-foreground focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2"
            >
              {item.label}
            </Link>
          ))}
          <CartLink />
          <AccountNav />
          <ThemeToggle />
        </nav>
      </div>
    </header>
  );
}
