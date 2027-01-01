<?php

namespace Database\Seeders;

use App\Models\Student;
use Illuminate\Database\Seeder;
use Illuminate\Support\Facades\DB;

/** Du lieu cho B2-06: 3 yeu cau cua SV005, trong do 2 yeu cau trung created_at. */
class Tv4Bai2Seeder extends Seeder
{
    public function run(): void
    {
        $id = Student::where('student_code', 'SV005')->value('id');
        // Them theo thu tu nay thi id tang dan: MOI < CU-1 < CU-2
        foreach ([
            ['TV4-MOI', 'enrollment', '2026-12-10 08:00:00'],
            ['TV4-CU-1', 'transcript', '2026-12-01 08:00:00'],
            ['TV4-CU-2', 'tuition', '2026-12-01 08:00:00'],
        ] as [$code, $type, $time]) {
            DB::table('certificate_requests')->updateOrInsert(['request_code' => $code], [
                'student_id' => $id, 'certificate_type' => $type, 'purpose' => 'personal_file',
                'quantity' => 1, 'contact_email' => 'sv005@stl.test', 'delivery_method' => 'office',
                'status' => 'completed', 'created_at' => $time, 'updated_at' => $time,
            ]);
        }
    }
}
