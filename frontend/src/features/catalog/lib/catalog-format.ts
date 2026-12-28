import type {
  FragranceFamily,
  ProductGender,
  ProductSort,
  ProductType,
} from "@/features/catalog/types/catalog";

const priceFormatter = new Intl.NumberFormat("en-IN", {
  style: "currency",
  currency: "INR",
  maximumFractionDigits: 0,
});

export function formatPricePaise(pricePaise: number): string {
  return priceFormatter.format(pricePaise / 100);
}

export function formatSizeMl(sizeMl: number): string {
  return `${sizeMl} ml`;
}

export const PRODUCT_TYPE_LABELS: Record<ProductType, string> = {
  "car-perfume": "Car Perfume",
  "attar-oil": "Attar Oil",
  "body-spray": "Body Spray",
};

export const PRODUCT_TYPE_PLURAL_LABELS: Record<ProductType, string> = {
  "car-perfume": "Car Perfumes",
  "attar-oil": "Attar Oils",
  "body-spray": "Body Sprays",
};

export const FRAGRANCE_FAMILY_LABELS: Record<FragranceFamily, string> = {
  woody: "Woody",
  amber: "Amber",
  citrus: "Citrus",
  aquatic: "Aquatic",
  floral: "Floral",
  musk: "Musk",
};

export const GENDER_LABELS: Record<ProductGender, string> = {
  men: "Men",
  women: "Women",
  unisex: "Unisex",
};

export const PRODUCT_SORT_LABELS: Record<ProductSort, string> = {
  newest: "Newest",
  price_asc: "Price: Low to High",
  price_desc: "Price: High to Low",
  name_asc: "Name: A to Z",
};

export function productImagePath(slug: string): string {
  return `/images/products/${slug}.jpg`;
}
