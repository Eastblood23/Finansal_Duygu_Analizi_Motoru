import { useState, useEffect, useMemo } from 'react';
import {
  ComposedChart, BarChart, Line, Bar, Cell, XAxis, YAxis, CartesianGrid,
  Tooltip, ReferenceLine, ResponsiveContainer
} from 'recharts';
import { Activity, Info } from 'lucide-react';

const COLORS = {
  price: '#60a5fa',
  positive: '#34d399',
  negative: '#f87171',
  neutral: '#94a3b8',
  grid: 'rgba(255,255,255,0.06)',
  axis: '#94a3b8'
};

const RELEVANCE_LABELS = {
  direct: 'Doğrudan haber verisi',
  indirect: 'Dolaylı haber verisi',
  none: 'Haber duygusu uygulanamaz'
};

const ASSETS = [
  { value: 'BTC', label: 'Bitcoin' },
  { value: 'BIST100', label: 'BIST 100' },
  { value: 'GOLD', label: 'Altın' },
  { value: 'USD_TRY', label: 'Dolar/TL' },
  { value: 'EUR_TRY', label: 'Euro/TL' }
];
const RANGES = [7, 30];
const DAY_MS = 86400000;

// Son N takvim gününe ait satırları döndürür (veri yetersizse tümünü).
const sliceRange = (rows, days) => {
  if (!rows.length || days >= 30) return rows;
  const last = Date.parse(`${rows[rows.length - 1].date}T00:00:00Z`);
  if (Number.isNaN(last)) return rows;
  const cutoff = last - (days - 1) * DAY_MS;
  const sliced = rows.filter(row => Date.parse(`${row.date}T00:00:00Z`) >= cutoff);
  return sliced.length >= 2 ? sliced : rows;
};

const Y_AXIS_WIDTH = 56;
const CHART_MARGIN = { top: 10, right: 12, bottom: 0, left: 0 };
const DEFAULT_MIN_NEWS = 3;
const SENTIMENT_THRESHOLD = 0.15;

const currencyPrefix = (symbol) =>
  ['USD_TRY', 'EUR_TRY'].includes(symbol) ? '₺' : symbol === 'BIST100' ? '' : '$';

// Dar fiyat aralıklarında "3.8k, 3.8k" gibi tekrar eden etiketleri önlemek için tam sayı gösterilir.
const formatAxisPrice = (value) =>
  value >= 1000
    ? Number(value).toLocaleString('tr-TR', { maximumFractionDigits: 0 })
    : String(Number(Number(value).toFixed(2)));

const formatNumber = (value, digits = 2) =>
  Number(value).toLocaleString('tr-TR', { maximumFractionDigits: digits });

const formatPercent = (value) =>
  `${value > 0 ? '+' : ''}${Number(value).toLocaleString('tr-TR', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}%`;

const shortDate = (date) => {
  const [, month, day] = String(date).split('-');
  return day && month ? `${day}.${month}` : date;
};

const longDate = (date) => {
  const [year, month, day] = String(date).split('-');
  return year && month && day ? `${day}.${month}.${year}` : date;
};

const sentimentLabel = (score) => {
  if (score === null || score === undefined) return null;
  if (score >= SENTIMENT_THRESHOLD) return { text: 'Olumlu', color: COLORS.positive };
  if (score <= -SENTIMENT_THRESHOLD) return { text: 'Olumsuz', color: COLORS.negative };
  return { text: 'Nötr', color: COLORS.neutral };
};

const tooltipBox = {
  padding: '10px 12px',
  border: '1px solid rgba(255,255,255,0.1)',
  fontSize: '13px',
  lineHeight: 1.5,
  minWidth: '170px'
};

const PriceTooltip = ({ active, payload, prefix }) => {
  if (!active || !payload || !payload.length) return null;
  const row = payload[0].payload;
  return (
    <div className="glass-panel" style={tooltipBox}>
      <div style={{ color: '#fff', fontWeight: 600, marginBottom: 4 }}>{longDate(row.date)}</div>
      <div style={{ color: COLORS.price }}>Fiyat: {prefix}{formatNumber(row.price)}</div>
      {row.change_pct !== null && row.change_pct !== undefined && (
        <div style={{ color: row.change_pct >= 0 ? COLORS.positive : COLORS.negative }}>
          Günlük değişim: {formatPercent(row.change_pct)}
        </div>
      )}
    </div>
  );
};

const SentimentTooltip = ({ active, payload, minNews }) => {
  if (!active || !payload || !payload.length) return null;
  const row = payload[0].payload;
  const label = sentimentLabel(row.sentiment_score);
  return (
    <div className="glass-panel" style={tooltipBox}>
      <div style={{ color: '#fff', fontWeight: 600, marginBottom: 4 }}>{longDate(row.date)}</div>
      {label ? (
        <>
          <div style={{ color: label.color }}>
            Duygu: {label.text} ({row.sentiment_score > 0 ? '+' : ''}{formatNumber(row.sentiment_score)})
          </div>
          <div style={{ color: COLORS.axis }}>
            {row.news_count} haber: {row.positive} olumlu · {row.negative} olumsuz · {row.neutral} nötr
          </div>
          {row.news_count < minNews && (
            <div style={{ color: '#fbbf24', marginTop: 4 }}>Az haber: bu günün skoru güvenilir değil.</div>
          )}
        </>
      ) : (
        <div style={{ color: COLORS.axis }}>Bu gün için haber yok.</div>
      )}
    </div>
  );
};

const SummaryChip = ({ label, value, color }) => (
  <div style={{
    padding: '8px 14px', borderRadius: 10, background: 'rgba(255,255,255,0.04)',
    border: '1px solid rgba(255,255,255,0.08)', minWidth: 0
  }}>
    <div style={{ fontSize: '0.72rem', color: COLORS.axis, textTransform: 'uppercase', letterSpacing: '0.04em' }}>{label}</div>
    <div style={{ fontSize: '1.05rem', fontWeight: 600, color: color || '#fff' }}>{value}</div>
  </div>
);

const LegendDot = ({ color, label, faded }) => (
  <span style={{ display: 'inline-flex', alignItems: 'center', gap: 6, fontSize: '0.78rem', color: COLORS.axis }}>
    <span style={{ width: 10, height: 10, borderRadius: 2, background: color, opacity: faded ? 0.35 : 1 }} />
    {label}
  </span>
);

const CorrelationChart = () => {
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [symbol, setSymbol] = useState('BTC');
  const [range, setRange] = useState(30);

  useEffect(() => {
    const controller = new AbortController();
    const fetchCorrelation = async () => {
      setLoading(true);
      setError(null);
      try {
        const response = await fetch(`/api/correlation/${encodeURIComponent(symbol)}`, { signal: controller.signal });
        if (!response.ok) {
          throw new Error('Korelasyon verisi çekilemedi.');
        }
        const body = await response.json();
        setResult({ ...body, data: Array.isArray(body.data) ? body.data : [] });
      } catch (err) {
        if (err.name === 'AbortError') return;
        setResult(null);
        setError(err.message);
      } finally {
        if (!controller.signal.aborted) setLoading(false);
      }
    };

    fetchCorrelation();
    return () => controller.abort();
  }, [symbol]);

  const allData = useMemo(() => result?.data ?? [], [result]);
  const data = useMemo(() => sliceRange(allData, range), [allData, range]);
  const relevance = result?.sentiment_relevance ?? 'direct';
  const minNews = result?.min_reliable_news ?? DEFAULT_MIN_NEWS;
  const hasSentiment = relevance !== 'none';
  const prefix = currencyPrefix(symbol);

  const summary = useMemo(() => {
    if (!data.length) return null;
    const first = data[0].price;
    const last = data[data.length - 1].price;
    const priceChange = first > 0 ? ((last - first) / first) * 100 : null;
    let totalNews = 0;
    let weighted = 0;
    for (const row of data) {
      if (row.news_count > 0 && typeof row.sentiment_score === 'number') {
        totalNews += row.news_count;
        weighted += row.sentiment_score * row.news_count;
      }
    }
    return { priceChange, totalNews, avgSentiment: totalNews > 0 ? weighted / totalNews : null };
  }, [data]);

  const avgLabel = summary ? sentimentLabel(summary.avgSentiment) : null;

  return (
    <div className="comparison-panel glass-panel" style={{ marginTop: '2rem', padding: '1.5rem' }}>
      <div className="comparison-header" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.75rem', gap: '1rem' }}>
        <h3 style={{ margin: 0, fontSize: '1.2rem', color: '#fff', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
          <Activity size={20} color="#00ffcc" />
          Haber Duygusu ve Fiyat Karşılaştırması
        </h3>
        <div className="segmented" role="group" aria-label="Varlık seçin">
          {ASSETS.map(asset => (
            <button
              type="button"
              key={asset.value}
              className="segmented-btn"
              aria-pressed={symbol === asset.value}
              onClick={() => setSymbol(asset.value)}
            >
              {asset.label}
            </button>
          ))}
        </div>
      </div>

      <p style={{ margin: '0 0 1rem', fontSize: '0.85rem', color: COLORS.axis, lineHeight: 1.5 }}>
        Son {range} günde fiyatın seyri ile haberlerin günlük duygusu. Duygu, o gün yayımlanan haberlerin
        ortalama olumlu/olumsuz eğilimidir (−1 ile +1 arası). İkisi arasındaki ilişki nedensellik göstermez.
      </p>

      <div style={{ display: 'flex', justifyContent: 'flex-end', alignItems: 'center', gap: '0.6rem', marginBottom: '0.75rem' }}>
        <span style={{ fontSize: '0.78rem', color: COLORS.axis }}>Dönem</span>
        <div className="segmented small" role="group" aria-label="Dönem seçin">
          {RANGES.map(days => (
            <button type="button" key={days} className="segmented-btn" aria-pressed={range === days} onClick={() => setRange(days)}>
              {days} gün
            </button>
          ))}
        </div>
      </div>

      {loading ? (
        <div role="status" aria-busy="true" aria-label="Karşılaştırma verisi yükleniyor">
          <div className="skeleton" style={{ height: 220 }} />
          <div className="skeleton" style={{ height: 170, marginTop: 14 }} />
        </div>
      ) : error ? (
        <div className="error-box glass-panel" style={{ height: '300px', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
          Bağlantı Hatası: {error}
        </div>
      ) : data.length === 0 ? (
        <div className="loading-state" style={{ height: '300px' }}>
          <p>Yeterli veri bulunamadı.</p>
        </div>
      ) : (
        <>
          <div style={{ display: 'flex', gap: '0.75rem', flexWrap: 'wrap', marginBottom: '1rem' }}>
            {summary.priceChange !== null && (
              <SummaryChip
                label={`${range} günlük fiyat değişimi`}
                value={formatPercent(summary.priceChange)}
                color={summary.priceChange >= 0 ? COLORS.positive : COLORS.negative}
              />
            )}
            {hasSentiment && (
              <>
                <SummaryChip label="Analiz edilen haber" value={summary.totalNews} />
                <SummaryChip
                  label="Ortalama duygu"
                  value={avgLabel ? `${avgLabel.text} (${summary.avgSentiment > 0 ? '+' : ''}${formatNumber(summary.avgSentiment)})` : 'Veri yok'}
                  color={avgLabel ? avgLabel.color : COLORS.axis}
                />
              </>
            )}
          </div>

          <div style={{
            display: 'flex', gap: '0.6rem', alignItems: 'flex-start', padding: '10px 12px', marginBottom: '1rem',
            borderRadius: 10, background: 'rgba(96,165,250,0.07)', border: '1px solid rgba(96,165,250,0.18)'
          }}>
            <Info size={16} color={COLORS.price} style={{ flexShrink: 0, marginTop: 2 }} />
            <div style={{ fontSize: '0.82rem', color: '#cbd5e1', lineHeight: 1.5 }}>
              <strong style={{ color: '#fff' }}>{RELEVANCE_LABELS[relevance]}.</strong>{' '}
              {result?.sentiment_note}
            </div>
          </div>

          <div style={{ fontSize: '0.78rem', color: COLORS.axis, margin: '0 0 4px 4px' }}>
            Fiyat{currencyPrefix(symbol) && ` (${currencyPrefix(symbol)})`}
          </div>
          <div className="corr-plot" style={{ width: '100%', height: hasSentiment ? 220 : 300 }}>
            <ResponsiveContainer width="100%" height="100%">
              <ComposedChart data={data} syncId="correlation" margin={CHART_MARGIN}>
                <CartesianGrid strokeDasharray="3 3" stroke={COLORS.grid} vertical={false} />
                <XAxis
                  dataKey="date"
                  stroke={COLORS.axis}
                  tick={{ fill: COLORS.axis, fontSize: 12 }}
                  tickFormatter={shortDate}
                  tickMargin={8}
                  minTickGap={24}
                  hide={hasSentiment}
                />
                <YAxis
                  stroke={COLORS.price}
                  width={Y_AXIS_WIDTH}
                  domain={['auto', 'auto']}
                  tickFormatter={formatAxisPrice}
                  tick={{ fill: COLORS.price, fontSize: 12 }}
                />
                <Tooltip content={<PriceTooltip prefix={prefix} />} />
                <Line
                  type="monotone"
                  dataKey="price"
                  name="Fiyat"
                  stroke={COLORS.price}
                  strokeWidth={2.5}
                  dot={false}
                  activeDot={{ r: 5 }}
                  isAnimationActive={false}
                />
              </ComposedChart>
            </ResponsiveContainer>
          </div>

          {hasSentiment && (
            <>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 8, margin: '12px 0 4px 4px' }}>
                <span style={{ fontSize: '0.78rem', color: COLORS.axis }}>Günlük haber duygusu</span>
                <span style={{ display: 'inline-flex', gap: 12, flexWrap: 'wrap' }}>
                  <LegendDot color={COLORS.positive} label="Olumlu" />
                  <LegendDot color={COLORS.negative} label="Olumsuz" />
                  <LegendDot color={COLORS.neutral} label={`Az haber (<${minNews})`} faded />
                </span>
              </div>
              <div className="corr-plot" style={{ width: '100%', height: 170 }}>
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={data} syncId="correlation" margin={{ ...CHART_MARGIN, bottom: 4 }}>
                    <CartesianGrid strokeDasharray="3 3" stroke={COLORS.grid} vertical={false} />
                    <XAxis
                      dataKey="date"
                      stroke={COLORS.axis}
                      tick={{ fill: COLORS.axis, fontSize: 12 }}
                      tickFormatter={shortDate}
                      tickMargin={8}
                      minTickGap={24}
                    />
                    <YAxis
                      stroke={COLORS.axis}
                      width={Y_AXIS_WIDTH}
                      domain={[-1, 1]}
                      ticks={[-1, 0, 1]}
                      tick={{ fill: COLORS.axis, fontSize: 12 }}
                    />
                    <ReferenceLine y={0} stroke="rgba(255,255,255,0.25)" />
                    <Tooltip content={<SentimentTooltip minNews={minNews} />} cursor={{ fill: 'rgba(255,255,255,0.05)' }} />
                    <Bar dataKey="sentiment_score" name="Duygu" isAnimationActive={false} maxBarSize={18}>
                      {data.map((row) => {
                        const label = sentimentLabel(row.sentiment_score);
                        const color = label ? label.color : COLORS.neutral;
                        const reliable = row.news_count >= minNews;
                        return <Cell key={row.timestamp} fill={color} fillOpacity={reliable ? 0.95 : 0.35} />;
                      })}
                    </Bar>
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </>
          )}
        </>
      )}
    </div>
  );
};

export default CorrelationChart;
