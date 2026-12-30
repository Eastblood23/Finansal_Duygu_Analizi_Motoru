// Arayüzde tüm sayılar Türkçe biçimde gösterilir (binlik ayracı nokta, ondalık virgül).
export const formatDecimal = (value, minimumFractionDigits = 2, maximumFractionDigits = minimumFractionDigits) =>
  Number(value).toLocaleString('tr-TR', { minimumFractionDigits, maximumFractionDigits });
