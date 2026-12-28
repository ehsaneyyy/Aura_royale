export const siteName = "Aura Royale";

export const siteTitleTemplate = `%s | ${siteName}`;

export const homeTitle = `${siteName} | Luxury Car Perfumes, Attar Oils & Body Sprays`;

export const siteUrl = (
  process.env.NEXT_PUBLIC_SITE_URL ?? "https://aura-royale.vercel.app"
).replace(/\/+$/, "");

export const siteDescription =
  "Discover Aura Royale luxury car perfumes, attar oils, and body sprays crafted to linger. Shop fine fragrance with free shipping across India.";

export const productSlugs = [
  "velvet-oud-car-perfume",
  "midnight-amber-car-perfume",
  "citrus-aria-car-perfume",
  "aqua-vetiver-car-perfume",
  "white-musk-bloom-car-perfume",
  "velvet-oud-attar-oil",
  "white-musk-attar-oil",
  "aqua-vetiver-body-spray",
  "rose-elixir-body-spray",
] as const;

export const socialImage = {
  url: "/images/products/velvet-oud-car-perfume.jpg",
  width: 3840,
  height: 4800,
  alt: "Aura Royale Velvet Oud Car Perfume",
};
