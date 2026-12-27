<?php

namespace Tests\Unit;

use App\Services\CreditLoadPolicy;
use PHPUnit\Framework\Attributes\DataProvider;
use PHPUnit\Framework\TestCase;

class CreditLoadPolicyTest extends TestCase
{
    public static function creditCases(): array
    {
        return [
            'ordinary accepted registration' => [12, 3, true, null, 15],
            'ordinary rejected registration' => [28, 5, false, 'REG_CREDIT_LIMIT', 33],
            'B1-01 total 29 valid' => [26, 3, true, null, 29],
            'B1-01 total 30 boundary valid' => [27, 3, true, null, 30],
            'B1-01 total 31 over limit' => [28, 3, false, 'REG_CREDIT_LIMIT', 31],
            'B1-01 current 0 requested 1' => [0, 1, true, null, 1],
            'B1-01 current -1 invalid' => [-1, 3, false, 'REG_CREDIT_INPUT', 2],
            'B1-01 requested -1 invalid' => [15, -1, false, 'REG_CREDIT_INPUT', 14],
            'B1-01 requested 0 invalid' => [15, 0, false, 'REG_CREDIT_INPUT', 15],
            'B1-01 invalid input and over 30' => [35, 0, false, 'REG_CREDIT_INPUT', 35],
        ];
    }

    #[DataProvider('creditCases')]
    public function test_it_evaluates_sample_credit_cases(
        int $current,
        int $requested,
        bool $allowed,
        ?string $code,
        int $total,
    ): void {
        $result = (new CreditLoadPolicy)->evaluate($current, $requested);

        $this->assertSame($allowed, $result['allowed']);
        $this->assertSame($code, $result['code']);
        $this->assertSame($current, $result['current_credits']);
        $this->assertSame($requested, $result['requested_credits']);
        $this->assertSame($total, $result['total_credits']);
        $this->assertSame(CreditLoadPolicy::MAX_CREDITS_PER_TERM, $result['max_credits']);
    }
}