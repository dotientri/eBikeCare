class VehicleCatalogItem {
  const VehicleCatalogItem({
    required this.brand,
    required this.model,
    required this.price,
    required this.sourceUrl,
  });

  final String brand;
  final String model;
  final String price;
  final String sourceUrl;
}

const vehicleBrands = ['Dat Bike', 'VinFast', 'YADEA'];

const featuredElectricBikes = [
  VehicleCatalogItem(
    brand: 'Dat Bike',
    model: 'ERA E1',
    price: '33.900.000–34.900.000 ₫',
    sourceUrl: 'https://dat.bike/product/dat-bike-era-e1/',
  ),
  VehicleCatalogItem(
    brand: 'Dat Bike',
    model: 'ERA E2',
    price: '29.900.000 ₫',
    sourceUrl: 'https://dat.bike/product/dat-bike-era-e2/',
  ),
  VehicleCatalogItem(
    brand: 'Dat Bike',
    model: 'Quantum S3',
    price: '34.900.000–35.900.000 ₫',
    sourceUrl: 'https://dat.bike/product/dat-bike-quantum-s3-gia-full/',
  ),
  VehicleCatalogItem(
    brand: 'VinFast',
    model: 'Viper',
    price: '35.000.000 ₫',
    sourceUrl: 'https://vinfastauto.com/vn_vi/xe-may-dien-vinfast-viper',
  ),
  VehicleCatalogItem(
    brand: 'VinFast',
    model: 'Feliz II',
    price: '23.000.000 ₫',
    sourceUrl: 'https://vinfastauto.com/vn_vi/xe-may-dien-vinfast-feliz-II',
  ),
  VehicleCatalogItem(
    brand: 'VinFast',
    model: 'Evo Grand',
    price: '22.500.000 ₫',
    sourceUrl: 'https://vinfastauto.com/vn_vi/xe-may-dien',
  ),
  VehicleCatalogItem(
    brand: 'YADEA',
    model: 'Osta',
    price: '28.990.000–34.990.000 ₫',
    sourceUrl: 'https://www.yadea.com.vn/thong-tin-san-pham/yadea-osta-2026/',
  ),
  VehicleCatalogItem(
    brand: 'YADEA',
    model: 'Voltguard U80 2Pin',
    price: '38.990.000 ₫',
    sourceUrl: 'https://www.yadea.com.vn/thong-tin-san-pham/yadea-voltguard-u80-2pin/',
  ),
  VehicleCatalogItem(
    brand: 'YADEA',
    model: 'Xmen Neo',
    price: '17.490.000 ₫',
    sourceUrl: 'https://www.yadea.com.vn/thong-tin-san-pham/yadea-xmen-neo/',
  ),
];

const vehiclePricesCheckedAt = '06/11/2026';
