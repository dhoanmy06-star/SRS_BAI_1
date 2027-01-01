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
            'B1-01-TC01 ordinary accepted registration' => [12, 3, true, null, 15],
            'B1-01-TC02 ordinary rejected registration' => [28, 5, false, 'REG_CREDIT_LIMIT', 33],
            'B1-01-TC03 total 29 valid' => [26, 3, true, null, 29],
            'B1-01-TC04 total 30 boundary valid' => [27, 3, true, null, 30],
            'B1-01-TC05 total 31 over limit' => [28, 3, false, 'REG_CREDIT_LIMIT', 31],
            'B1-01-TC06 current 0 requested 1' => [0, 1, true, null, 1],
            'B1-01-TC07 current -1 invalid' => [-1, 3, false, 'REG_CREDIT_INPUT', 2],
            'B1-01-TC08 requested -1 invalid' => [15, -1, false, 'REG_CREDIT_INPUT', 14],
            'B1-01-TC09 requested 0 invalid' => [15, 0, false, 'REG_CREDIT_INPUT', 15],
            'B1-01-TC10 invalid input and over 30' => [35, 0, false, 'REG_CREDIT_INPUT', 35],
            // Bien 3 gia tri: current 0 (-1, 0, 1) va requested 1 (0, 1, 2)
            'B1-01-TC11 current 1 valid' => [1, 3, true, null, 4],
            'B1-01-TC12 requested 2 valid' => [12, 2, true, null, 14],
            // Hai luat con lai cua bang quyet dinh
            'B1-01-TC13 current -1 and total over 30' => [-1, 32, false, 'REG_CREDIT_INPUT', 31],
            'B1-01-TC14 both inputs invalid' => [-1, 0, false, 'REG_CREDIT_INPUT', -1],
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
        $this->assertSame(30, $result['max_credits']); // 30 lay tu SRS, khong lay tu hang so trong app
    }
}
