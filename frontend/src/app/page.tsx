import type { Metadata } from "next";
import { ArrowRight, CarFront, Droplets, Wind } from "lucide-react";
import Image from "next/image";
import Link from "next/link";

import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { FeaturedProducts } from "@/features/catalog/components/featured-products";
import {
  homeTitle,
  siteDescription,
  siteName,
  siteUrl,
  socialImage,
} from "@/lib/site";

export const metadata: Metadata = {
  title: { absolute: homeTitle },
  description: siteDescription,
  alternates: { canonical: "/" },
  openGraph: {
    title: homeTitle,
    description: siteDescription,
    url: siteUrl,
    siteName,
    images: [socialImage],
  },
};

const categories = [
  {
    type: "car-perfume",
    title: "Car Perfumes",
    description:
      "Smoky ouds and luminous ambers blended to make every drive feel considered.",
    icon: CarFront,
  },
  {
    type: "attar-oil",
    title: "Attar Oils",
    description:
      "Concentrated oil perfumes that bloom slowly on the skin and linger for hours.",
    icon: Droplets,
  },
  {
    type: "body-spray",
    title: "Body Sprays",
    description:
      "Light, wearable mists for an effortless veil of fragrance from morning to night.",
    icon: Wind,
  },
];

export default function Home() {
  return (
    <main className="flex flex-1 flex-col">
      <section className="relative overflow-hidden border-b border-border/70 bg-secondary/30">
        <div
          aria-hidden="true"
          className="pointer-events-none absolute -right-24 -top-24 size-96 rounded-full bg-primary/10 blur-3xl"
        />
        <div
          aria-hidden="true"
          className="pointer-events-none absolute -bottom-32 left-1/4 size-72 rounded-full bg-accent/40 blur-3xl"
        />
        <div className="relative mx-auto grid w-full max-w-6xl gap-12 px-6 py-16 sm:py-24 lg:grid-cols-[minmax(0,1.1fr)_minmax(0,0.9fr)] lg:items-center lg:py-28">
          <div className="space-y-7">
            <span className="inline-flex w-fit items-center rounded-full border border-primary/25 bg-background/70 px-3.5 py-1.5 text-[0.65rem] font-semibold uppercase tracking-[0.28em] text-primary">
              Aura Royale · Fine Fragrance
            </span>
            <div className="space-y-5">
              <h1 className="max-w-2xl font-serif text-5xl font-semibold leading-[1.05] text-foreground sm:text-6xl lg:text-7xl">
                Fragrance crafted for quiet luxury.
              </h1>
              <p className="max-w-xl text-base leading-7 text-muted-foreground sm:text-lg">
                Car perfumes, attar oils, and body sprays made to linger. One
                considered collection, blended for everyday indulgence.
              </p>
            </div>
            <div className="flex flex-col gap-3 sm:flex-row">
              <Button asChild className="h-12 px-6">
                <Link href="/products">
                  Explore the collection
                  <ArrowRight />
                </Link>
              </Button>
              <Button asChild variant="outline" className="h-12 px-6">
                <Link href="/products?type=car-perfume">
                  Shop car perfumes
                </Link>
              </Button>
            </div>
            <div className="flex flex-wrap items-center gap-x-6 gap-y-2 pt-1 text-sm text-muted-foreground">
              <span>50, 100 &amp; 150 ml</span>
              <span>From ₹199</span>
              <span>Free shipping</span>
            </div>
          </div>

          <div className="hidden lg:block">
            <Link
              href="/products/velvet-oud-car-perfume"
              className="group relative mx-auto block aspect-[4/5] w-full max-w-sm overflow-hidden rounded-[2rem] border border-border/70 bg-[#171310] shadow-xl outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-4"
            >
              <Image
                src="/images/hero-final.jpg"
                alt="Velvet Oud Car Perfume"
                fill
                unoptimized
                priority
                sizes="380px"
                className="object-cover transition-transform duration-700 group-hover:scale-105"
              />
              <div className="absolute inset-x-0 bottom-0 bg-gradient-to-t from-black/85 via-black/40 to-transparent p-7 pt-24 text-white">
                <p className="text-[0.65rem] font-semibold uppercase tracking-[0.28em] text-amber-200">
                  The signature
                </p>
                <p className="mt-2 font-serif text-3xl font-semibold">
                  Velvet Oud
                </p>
                <p className="mt-1 text-sm text-white/75">
                  Car perfume · Woody · Unisex
                </p>
              </div>
            </Link>
          </div>
        </div>
      </section>

      <section className="mx-auto w-full max-w-6xl space-y-8 px-6 py-16 sm:py-20">
        <div className="max-w-2xl space-y-2">
          <p className="text-xs font-semibold uppercase tracking-[0.3em] text-primary">
            Shop by ritual
          </p>
          <h2 className="font-serif text-4xl font-semibold leading-tight text-foreground sm:text-5xl">
            Three ways to wear Aura Royale.
          </h2>
        </div>
        <div className="grid gap-6 md:grid-cols-3">
          {categories.map((category) => (
            <Link
              key={category.type}
              href={`/products?type=${category.type}`}
              className="group rounded-xl outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2"
            >
              <Card className="h-full gap-0 border border-border/70 bg-card py-0 shadow-sm transition-all duration-300 group-hover:-translate-y-1 group-hover:border-primary/40 group-hover:shadow-md">
                <CardContent className="flex h-full flex-col gap-4 p-7">
                  <div className="flex items-center justify-between">
                    <span className="flex size-11 items-center justify-center rounded-full bg-primary/10 text-primary">
                      <category.icon className="size-5" />
                    </span>
                    <ArrowRight className="size-4 text-muted-foreground transition-transform group-hover:translate-x-1 group-hover:text-primary" />
                  </div>
                  <div className="space-y-2">
                    <h3 className="font-serif text-3xl font-semibold text-foreground">
                      {category.title}
                    </h3>
                    <p className="text-sm leading-6 text-muted-foreground">
                      {category.description}
                    </p>
                  </div>
                </CardContent>
              </Card>
            </Link>
          ))}
        </div>
      </section>

      <section className="border-y border-border/70 bg-secondary/20">
        <div className="mx-auto w-full max-w-6xl space-y-8 px-6 py-16 sm:py-20">
          <div className="flex flex-col gap-4 sm:flex-row sm:items-end sm:justify-between">
            <div className="max-w-2xl space-y-2">
              <p className="text-xs font-semibold uppercase tracking-[0.3em] text-primary">
                Just landed
              </p>
              <h2 className="font-serif text-4xl font-semibold leading-tight text-foreground sm:text-5xl">
                Featured fragrances.
              </h2>
            </div>
            <Button asChild variant="outline" className="w-fit">
              <Link href="/products">
                View all fragrances
                <ArrowRight />
              </Link>
            </Button>
          </div>
          <FeaturedProducts />
        </div>
      </section>
    </main>
  );
}
