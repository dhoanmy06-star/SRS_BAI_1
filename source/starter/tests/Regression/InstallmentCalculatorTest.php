<?php

namespace Tests\Regression;

use App\Services\InstallmentCalculator;
use InvalidArgumentException;
use PHPUnit\Framework\Attributes\DataProvider;
use PHPUnit\Framework\TestCase;

class InstallmentCalculatorTest extends TestCase
{
    public static function installmentCases(): array
    {
        return [
            'TC-B105-01: chia đều' => [
                1_200_000, 3, [400_000, 400_000, 400_000]
            ],

            'TC-B105-02: chia thành một đợt' => [
                100, 1, [100]
            ],

            'TC-B105-03: tổng tiền bằng 0' => [
                0, 3, [0, 0, 0]
            ],

            'TC-B105-04: chia có số dư' => [
                10, 3, [4, 3, 3]
            ],

            'TC-B105-05: số tiền nhỏ hơn số đợt' => [
                2, 3, [1, 1, 0]
            ],

            'TC-B105-06: chia thành 12 đợt' => [
                120, 12, [10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10]
            ],

            'TC-B105-07: số tiền lớn' => [
                1_000_000, 4, [250_000, 250_000, 250_000, 250_000]
            ],

            'TC-B105-08: chia có số dư' => [
                11, 4, [3, 3, 3, 2]
            ],

            'TC-B105-09: chia số tiền nhỏ' => [
                5, 2, [3, 2]
            ],

            'TC-B105-10: số dư 1' => [
                101, 2, [51, 50]
            ],

            'TC-B105-11: chia thành 11 đợt' => [
                100, 11, [10, 9, 9, 9, 9, 9, 9, 9, 9, 9, 9]
            ],

            'TC-B105-12: số tiền 2 chia 3 đợt' => [
                2, 3, [1, 1, 0]
            ],
        ];
    }

    #[DataProvider('installmentCases')]
    public function test_it_splits_the_total_exactly(
        int $total,
        int $parts,
        array $expected
    ): void {
        $result = (new InstallmentCalculator)->split($total, $parts);

        $this->assertSame($expected, $result);
        $this->assertSame($total, array_sum($result));
        $this->assertCount($parts, $result);
    }

    public function test_negative_total_is_rejected(): void
    {
        $this->expectException(InvalidArgumentException::class);

        (new InstallmentCalculator)->split(-1, 3);
    }

    public function test_zero_installments_are_rejected(): void
    {
        $this->expectException(InvalidArgumentException::class);

        (new InstallmentCalculator)->split(100, 0);
    }

    public function test_more_than_twelve_installments_are_rejected(): void
    {
        $this->expectException(InvalidArgumentException::class);

        (new InstallmentCalculator)->split(100, 13);
    }
}
