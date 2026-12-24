<?php
// PHP 8 (curl extension, no packages): the latest candles of one symbol, with the errors handled.
//   OTCFEED_API_KEY=otcf_... php candles.php po.EURUSD_otc 5m 20
// Run it on a server or the command line only. The key comes from the environment and travels in a header, never in the address.
declare(strict_types=1);

function otcfeed(string $path, array $query = []): array
{
    $key = getenv('OTCFEED_API_KEY') ?: throw new RuntimeException('Set OTCFEED_API_KEY');
    $base = rtrim(getenv('OTCFEED_BASE_URL') ?: 'https://otcfeed.com', '/');          // change only for tests
    for ($attempt = 0; ; $attempt++) {
        $headers = [];
        $curl = curl_init($base . $path . ($query ? '?' . http_build_query($query) : ''));
        curl_setopt_array($curl, [
            CURLOPT_RETURNTRANSFER => true,
            CURLOPT_TIMEOUT => 15,
            CURLOPT_HTTPHEADER => ['Authorization: Bearer ' . $key, 'Accept: application/json'],
            CURLOPT_HEADERFUNCTION => function ($c, string $line) use (&$headers): int {
                if (str_contains($line, ':')) { [$name, $value] = explode(':', $line, 2); $headers[strtolower(trim($name))] = trim($value); }
                return strlen($line);
            },
        ]);
        $body = curl_exec($curl);
        $status = curl_getinfo($curl, CURLINFO_RESPONSE_CODE);
        if ($body === false) throw new RuntimeException('network problem: ' . curl_error($curl));
        $data = json_decode($body, true);
        if ($status === 200 && is_array($data)) return $data + ['_requests_left_this_minute' => $headers['x-ratelimit-remaining'] ?? null];
        $code = $data['code'] ?? '';
        // Wait and try again only for the per-minute limit and server errors, at most 3 times. A used-up daily quota, a wrong key or a plan limit will not get better by retrying.
        $again = ($status === 429 && $code !== 'daily_quota_exceeded' && !str_contains(strtolower($data['error'] ?? ''), 'daily')) || $status >= 500;
        if (!$again || $attempt >= 3) throw new RuntimeException($status . ': ' . ($data['error'] ?? $data['detail'] ?? 'request failed'));
        sleep(min(30, (int) ($headers['retry-after'] ?? 2 ** $attempt)));
    }
}

$symbol = $argv[1] ?? 'EURUSD_otc';
$tf = $argv[2] ?? '1m';
$limit = (int) ($argv[3] ?? 10);
try {
    $answer = otcfeed('/v1/candles', ['symbol' => $symbol, 'tf' => $tf, 'limit' => $limit]);
} catch (RuntimeException $e) {
    fwrite(STDERR, 'OTCFeed error: ' . $e->getMessage() . PHP_EOL);
    exit(1);
}
foreach ($answer['candles'] as $c) {
    printf("%s UTC  open %.5f  high %.5f  low %.5f  close %.5f\n", gmdate('Y-m-d H:i', $c['time']), $c['open'], $c['high'], $c['low'], $c['close']);
}
echo count($answer['candles']), " candles; requests left this minute: ", $answer['_requests_left_this_minute'] ?? 'unknown', PHP_EOL;
