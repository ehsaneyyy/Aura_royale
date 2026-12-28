import type { Metadata } from "next";
import { Suspense } from "react";

import { Skeleton } from "@/components/ui/skeleton";
import { CatalogBrowser } from "@/features/catalog/components/catalog-browser";
import { ProductGridSkeleton } from "@/features/catalog/components/product-grid";
import { siteName, siteUrl, socialImage } from "@/lib/site";

const productsTitle = "Shop Fragrances";
const productsDescription =
  "Explore Aura Royale car perfumes, attar oils, and body sprays crafted to linger.";

export const metadata: Metadata = {
  title: productsTitle,
  description: productsDescription,
  alternates: { canonical: "/products" },
  openGraph: {
    title: `${productsTitle} | ${siteName}`,
    description: productsDescription,
    url: `${siteUrl}/products`,
    siteName,
    images: [socialImage],
  },
  twitter: {
    card: "summary_large_image",
    title: `${productsTitle} | ${siteName}`,
    description: productsDescription,
    images: [socialImage.url],
  },
};

export default function ProductsPage() {
  return (
    <main className="mx-auto flex w-full max-w-6xl flex-1 flex-col gap-8 px-6 py-16">
      <div className="max-w-2xl space-y-3">
        <p className="text-xs font-semibold uppercase tracking-[0.3em] text-primary">
          The Collection
        </p>
        <h1 className="font-serif text-4xl font-semibold leading-tight text-foreground sm:text-5xl">
          Find your signature scent.
        </h1>
        <p className="text-base leading-7 text-muted-foreground">
          Explore car perfumes, attar oils, and body sprays crafted by Aura
          Royale.
        </p>
      </div>
      <Suspense
        fallback={
          <div className="grid gap-8 lg:grid-cols-[17rem_1fr] lg:items-start">
            <Skeleton className="hidden h-[540px] w-full rounded-xl lg:block" />
            <ProductGridSkeleton />
          </div>
        }
      >
        <CatalogBrowser />
      </Suspense>
    </main>
  );
}
