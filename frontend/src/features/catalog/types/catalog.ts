export type ProductType = "car-perfume" | "attar-oil" | "body-spray";

export type FragranceFamily =
  | "woody"
  | "amber"
  | "citrus"
  | "aquatic"
  | "floral"
  | "musk";

export type ProductGender = "men" | "women" | "unisex";

export type ProductSort =
  | "newest"
  | "price_asc"
  | "price_desc"
  | "name_asc";

export type Brand = {
  id: string;
  name: string;
  slug: string;
};

export type ProductVariant = {
  id: string;
  size_ml: number;
  price_paise: number;
  sku: string;
  stock: number;
};

export type ProductImage = {
  url: string;
  alt_text: string;
  position: number;
};

export type ProductListItem = {
  id: string;
  name: string;
  slug: string;
  product_type: ProductType;
  brand: Brand;
  fragrance_family: FragranceFamily;
  gender: ProductGender;
  concentration: string;
  top_notes: string;
  heart_notes: string;
  base_notes: string;
  starting_price_paise: number;
  in_stock: boolean;
  image_url: string | null;
};

export type ProductDetail = {
  id: string;
  name: string;
  slug: string;
  product_type: ProductType;
  description: string;
  brand: Brand;
  fragrance_family: FragranceFamily;
  gender: ProductGender;
  concentration: string;
  top_notes: string;
  heart_notes: string;
  base_notes: string;
  variants: ProductVariant[];
  images: ProductImage[];
  created_at: string;
};

export type ProductListResponse = {
  items: ProductListItem[];
  total: number;
  page: number;
  page_size: number;
};

export type ProductListFilters = {
  search?: string;
  type?: ProductType;
  family?: FragranceFamily;
  gender?: ProductGender;
  minPricePaise?: number;
  maxPricePaise?: number;
  inStockOnly?: boolean;
  sort?: ProductSort;
  page?: number;
  pageSize?: number;
};
