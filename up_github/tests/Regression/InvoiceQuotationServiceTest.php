<?php

namespace Tests\Unit;

use App\Services\InstallmentCalculator;
use App\Services\InvoiceQuotationService;
use App\Services\TuitionCalculator;
use InvalidArgumentException;
use PHPUnit\Framework\Attributes\DataProvider;
use PHPUnit\Framework\TestCase;

/**
 * B1-07 (TV4) - SRS Bai 1, muc 9: InvoiceQuotationService::quote().
 * Kiem thu tich hop: chi goi quote(), hai calculator ben trong la module that.
 */
class InvoiceQuotationServiceTest extends TestCase
{
    private function service(): InvoiceQuotationService
    {
        return new InvoiceQuotationService(new TuitionCalculator, new InstallmentCalculator);
    }

    /** [credits, balance, so dot, base, balance dua vao tinh (null = SRS khong ro), total, cac dot] */
    public static function validCases(): array
    {
        return [
            'B1-07-TC01 thong thuong, 1 dot' => [3, 0, 1, 1350000, 0, 1350000, [1350000]],
            'B1-07-TC02 0 tin chi' => [0, 0, 1, 0, 0, 0, [0]],
            'B1-07-TC03 tin chi am tinh la 0' => [-1, 0, 1, 0, 0, 0, [0]],
            'B1-07-TC04 so du am tinh la 0' => [3, -1, 1, 1350000, 0, 1350000, [1350000]],
            'B1-07-TC05 so du le, chia 2 dot con du' => [3, 100001, 2, 1350000, 100001, 1249999, [625000, 624999]],
            'B1-07-TC06 so du nho hon hoc phi 1 dong' => [1, 449999, 2, 450000, 449999, 1, [1, 0]],
            'B1-07-TC07 so du bang hoc phi' => [1, 450000, 3, 450000, 450000, 0, [0, 0, 0]],
            'B1-07-TC08 so du lon hon hoc phi 1 dong' => [1, 450001, 1, 450000, null, 0, [0]],
            'B1-07-TC09 12 dot chia het' => [1, 0, 12, 450000, 0, 450000, array_fill(0, 12, 37500)],
            'B1-07-TC10 12 dot con du 7 dong' => [1, 5, 12, 450000, 5, 449995,
                [...array_fill(0, 7, 37500), ...array_fill(0, 5, 37499)]],
            // So du = 0 de loi so du khong che loi chia dot; 11 cung la can duoi cua bien 12
            'B1-07-TC15 11 dot con du 1 dong' => [1, 0, 11, 450000, 0, 450000, [40910, ...array_fill(0, 10, 40909)]],
            'B1-07-TC16 so du 1 dong' => [1, 1, 1, 450000, 1, 449999, [449999]],
        ];
    }

    #[DataProvider('validCases')]
    public function test_bao_gia_hop_le(
        int $credits,
        int $balance,
        int $count,
        int $base,
        ?int $usedBalance,
        int $total,
        array $installments,
    ): void {
        $q = $this->service()->quote($credits, $balance, $count);

        $this->assertSame($base, $q['base']);
        $this->assertArrayHasKey('creditBalance', $q);
        if ($usedBalance !== null) {
            $this->assertSame($usedBalance, $q['creditBalance']);
        }
        $this->assertSame($total, $q['total']);
        $this->assertSame($installments, $q['installments']);
        $this->assertSame($q['total'], array_sum($q['installments']));
    }

    /** B1-07-TC11: bo trong hai tham so sau thi so du = 0, so dot = 1. */
    public function test_tham_so_mac_dinh_tc11(): void
    {
        $q = $this->service()->quote(3);

        $this->assertSame(0, $q['creditBalance']);
        $this->assertSame(1350000, $q['total']);
        $this->assertSame([1350000], $q['installments']);
    }

    public static function invalidCounts(): array
    {
        return [
            'B1-07-TC12 0 dot' => [0],
            'B1-07-TC13 13 dot' => [13],
            'B1-07-TC14 so dot am' => [-1],
        ];
    }

    #[DataProvider('invalidCounts')]
    public function test_so_dot_sai_phat_sinh_ngoai_le(int $count): void
    {
        $this->expectException(InvalidArgumentException::class);
        $this->service()->quote(3, 0, $count);
    }
}
