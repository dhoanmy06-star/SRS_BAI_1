<?php

namespace Tests\Regression;

use App\Services\CreditLoadPolicy;
use App\Services\PrerequisiteChecker;
use App\Services\RegistrationEligibilityService;
use App\Services\ScheduleConflictChecker;
use PHPUnit\Framework\Attributes\DataProvider;
use PHPUnit\Framework\TestCase;
use Tests\Support\Stubs\CourseResultProviderStub;

class RegistrationEligibilityServiceTest extends TestCase
{
    /** @param array<int, int> $passedCourseIds */
    private function makeService(array $passedCourseIds): RegistrationEligibilityService
    {
        return new RegistrationEligibilityService(
            new CreditLoadPolicy(),
            new ScheduleConflictChecker(),
            new PrerequisiteChecker(),
            new CourseResultProviderStub($passedCourseIds),
        );
    }

    public static function eligibilityCases(): array
    {
        $registeredSlots = [
            ['weekday' => 2, 'start_time' => '08:00', 'end_time' => '10:00'],
        ];
        $otherDaySlot = ['weekday' => 3, 'start_time' => '08:00', 'end_time' => '10:00'];
        $adjacentSlot = ['weekday' => 2, 'start_time' => '10:00', 'end_time' => '12:00'];
        $overlapSlot  = ['weekday' => 2, 'start_time' => '09:00', 'end_time' => '11:00'];

        return [
            'TC01_du_dieu_kien_da_dat_tien_quyet' => [
                12, 3, $registeredSlots, $otherDaySlot, [101], [101],
                true, null, 15, null,
            ],
            'TC02_bien_tong_dung_30_khong_tien_quyet' => [
                27, 3, [], $otherDaySlot, [], [],
                true, null, 30, null,
            ],
            'TC03_lich_tiep_giap_khong_trung' => [
                15, 3, $registeredSlots, $adjacentSlot, [], [],
                true, null, 18, null,
            ],
            'TC04_current_credits_am' => [
                -1, 3, [], $otherDaySlot, [], [],
                false, 'REG_CREDIT_INPUT', null, null,
            ],
            'TC05_requested_credits_bang_0' => [
                12, 0, [], $otherDaySlot, [], [],
                false, 'REG_CREDIT_INPUT', null, null,
            ],
            'TC06_vuot_bien_30_tin_chi' => [
                28, 3, [], $otherDaySlot, [], [],
                false, 'REG_CREDIT_LIMIT', null, null,
            ],
            'TC07_trung_lich_giao_mot_phan' => [
                12, 3, $registeredSlots, $overlapSlot, [], [],
                false, 'REG_SCHEDULE_CONFLICT', null, null,
            ],
            'TC08_thieu_hoc_phan_tien_quyet' => [
                12, 3, [], $otherDaySlot, [101, 102], [101],
                false, 'REG_PREREQUISITE', null, [102],
            ],
            // Kiểm tra thứ tự ưu tiên theo SRS §8: Tín chỉ -> Trùng lịch -> Tiên quyết
            'TC09_uu_tien_vuot_tin_chi_truoc_trung_lich_va_tien_quyet' => [
                29, 3, $registeredSlots, $overlapSlot, [101], [],
                false, 'REG_CREDIT_LIMIT', null, null,
            ],
            'TC10_uu_tien_input_tin_chi_sai_truoc_trung_lich' => [
                -1, 3, $registeredSlots, $overlapSlot, [101], [],
                false, 'REG_CREDIT_INPUT', null, null,
            ],
            'TC11_uu_tien_trung_lich_truoc_tien_quyet' => [
                12, 3, $registeredSlots, $overlapSlot, [101], [],
                false, 'REG_SCHEDULE_CONFLICT', null, null,
            ],
        ];
    }

    /**
     * @param  array<int, array{weekday: int, start_time: string, end_time: string}>  $registeredSlots
     * @param  array{weekday: int, start_time: string, end_time: string}  $candidateSlot
     * @param  array<int, int>  $requiredCourseIds
     * @param  array<int, int>  $passedCourseIds
     * @param  array<int, int>|null  $expectedMissingIds
     */
    #[DataProvider('eligibilityCases')]
    public function test_evaluate_registration_eligibility(
        int $currentCredits,
        int $requestedCredits,
        array $registeredSlots,
        array $candidateSlot,
        array $requiredCourseIds,
        array $passedCourseIds,
        bool $expectedAllowed,
        ?string $expectedCode,
        ?int $expectedTotalCredits,
        ?array $expectedMissingIds,
    ): void {
        $service = $this->makeService($passedCourseIds);

        $result = $service->evaluate(
            1,
            $currentCredits,
            $requestedCredits,
            $registeredSlots,
            $candidateSlot,
            $requiredCourseIds,
        );

        $this->assertArrayHasKey('allowed', $result);
        $this->assertArrayHasKey('code', $result);
        $this->assertArrayHasKey('message', $result);
        $this->assertArrayHasKey('details', $result);

        $this->assertSame($expectedAllowed, $result['allowed']);
        $this->assertSame($expectedCode, $result['code']);
        $this->assertIsString($result['message']);
        $this->assertIsArray($result['details']);

        if ($expectedAllowed && $expectedTotalCredits !== null) {
            $this->assertSame($expectedTotalCredits, $result['details']['total_credits']);
            $this->assertSame(30, $result['details']['max_credits']);
        }

        if ($expectedMissingIds !== null) {
            $this->assertSame($expectedMissingIds, $result['details']['missing_course_ids']);
        }
    }
}