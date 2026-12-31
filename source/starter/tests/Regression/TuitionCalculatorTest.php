<?php

namespace Tests\Regression;

use App\Services\TuitionCalculator;
use PHPUnit\Framework\Attributes\DataProvider;
use PHPUnit\Framework\TestCase;

class TuitionCalculatorTest extends TestCase
{
    public static function tuitionCases(): array
    {
        return [
            // TC-TU-01: Học phí thông thường
            'TC-TU-01 - ordinary tuition' => [
                4, 0, 1800000, 0, 1800000
            ],

            // TC-TU-02: Số dư nhỏ hơn học phí
            'TC-TU-02 - balance smaller than base' => [
                4, 100000, 1800000, 100000, 1700000
            ],

            // TC-TU-03: Số dư bằng học phí
            'TC-TU-03 - balance equals base' => [
                4, 1800000, 1800000, 1800000, 0
            ],

            // TC-TU-04: Số dư lớn hơn học phí
            'TC-TU-04 - balance exceeds base' => [
                4, 2000000, 1800000, 2000000, 0
            ],

            // TC-TU-05: Số tín chỉ âm
            'TC-TU-05 - negative credits' => [
                -2, 0, 0, 0, 0
            ],

            // TC-TU-06: Số dư âm
            'TC-TU-06 - negative credit balance' => [
                4, -100000, 1800000, 0, 1800000
            ],

            // TC-TU-07: Số dư lẻ
            'TC-TU-07 - odd balance' => [
                4, 100001, 1800000, 100001, 1699999
            ],

            // TC-TU-08: Số tín chỉ bằng 0, số dư bằng 0
            'TC-TU-08 - zero credits and zero balance' => [
                0, 0, 0, 0, 0
            ],

            // TC-TU-09: Số tín chỉ bằng 0, số dư dương
            'TC-TU-09 - zero credits and positive balance' => [
                0, 100000, 0, 100000, 0
            ],

            // TC-TU-10: Số dư thấp hơn học phí 1 đồng
            'TC-TU-10 - balance one dong below base' => [
                3, 1349999, 1350000, 1349999, 1
            ],

            // TC-TU-11: Số dư cao hơn học phí 1 đồng
            'TC-TU-11 - balance one dong above base' => [
                3, 1350001, 1350000, 1350001, 0
            ],
        ];
    }

    #[DataProvider('tuitionCases')]
    public function test_it_calculates_tuition_correctly(
        int $credits,
        int $creditBalance,
        int $expectedBase,
        int $expectedCreditBalance,
        int $expectedTotal
    ): void {
        $calculator = new TuitionCalculator();

        $result = $calculator->calculate($credits, $creditBalance);

        $this->assertSame($expectedBase, $result['base']);
        $this->assertSame(
            $expectedCreditBalance,
            $result['creditBalance']
        );
        $this->assertSame($expectedTotal, $result['total']);
    }
}
