<?php

namespace Database\Seeders;

use App\Models\Course;
use App\Models\Student;
use Illuminate\Database\Seeder;
use Illuminate\Support\Facades\DB;

/** Du lieu cho B3-07: SV006 co mot dang ky con hieu luc thuoc hoc ky CU. */
class Tv4Bai3Seeder extends Seeder
{
    public function run(): void
    {
        $now = now();
        DB::table('terms')->updateOrInsert(['code' => 'TV4-CU'], [
            'name' => 'Học kỳ cũ TV4', 'open_at' => '2025-10-01', 'close_at' => '2026-02-01',
            'cancel_deadline' => '2026-01-15', 'is_active' => false, 'created_at' => $now, 'updated_at' => $now,
        ]);
        DB::table('course_sections')->updateOrInsert(['section_code' => 'TV4-CU-01'], [
            'course_id' => Course::where('code', 'BG103')->value('id'),
            'term_id' => DB::table('terms')->where('code', 'TV4-CU')->value('id'),
            'capacity' => 10, 'weekday' => 6, 'start_time' => '15:00', 'end_time' => '17:00',
            'room' => 'TV4', 'status' => 'published', 'created_at' => $now, 'updated_at' => $now,
        ]);
        DB::table('registrations')->updateOrInsert([
            'student_id' => Student::where('student_code', 'SV006')->value('id'),
            'section_id' => DB::table('course_sections')->where('section_code', 'TV4-CU-01')->value('id'),
        ], ['status' => 'active', 'created_at' => $now, 'updated_at' => $now]);
    }
}
