import Link from "next/link";

const footerLinks = [
  { href: "/products", label: "All fragrances" },
  { href: "/products?type=car-perfume", label: "Car Perfumes" },
  { href: "/products?type=attar-oil", label: "Attar Oils" },
  { href: "/products?type=body-spray", label: "Body Sprays" },
];

export function SiteFooter() {
  return (
    <footer className="mt-auto border-t border-border/70 bg-secondary/40">
      <div className="mx-auto grid w-full max-w-6xl gap-8 px-6 py-10 sm:grid-cols-[1.5fr_1fr]">
        <div className="space-y-3">
          <p className="font-serif text-2xl font-semibold text-foreground">
            Aura Royale
          </p>
          <p className="max-w-md text-sm leading-6 text-muted-foreground">
            Car perfumes, attar oils, and body sprays made to linger.
          </p>
        </div>
        <div className="space-y-3">
          <p className="text-xs font-semibold uppercase tracking-[0.22em] text-foreground">
            Explore
          </p>
          <ul className="space-y-2 text-sm text-muted-foreground">
            {footerLinks.map((link) => (
              <li key={link.href}>
                <Link
                  href={link.href}
                  className="rounded-sm outline-none transition-colors hover:text-foreground focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2"
                >
                  {link.label}
                </Link>
              </li>
            ))}
          </ul>
        </div>
      </div>
      <div className="border-t border-border/70">
        <div className="mx-auto w-full max-w-6xl px-6 py-4 text-xs text-muted-foreground">
          © Aura Royale. All rights reserved.
        </div>
      </div>
    </footer>
  );
}
