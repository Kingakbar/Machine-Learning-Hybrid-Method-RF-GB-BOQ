<?php

use Illuminate\Support\Facades\Schema;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Database\Migrations\Migration;

return new class extends Migration
{
    public function up(): void
    {
        Schema::create('optimasi_models', function (Blueprint $table) {
            $table->id();
            $table->string('project_name');
            $table->string('file_path')->nullable();
            $table->json('ai_parsed_data')->nullable();
            $table->json('training_result')->nullable();

            $table->text('error_message')->nullable(); // Tambahan untuk menyimpan error
            $table->string('status')->default('uploaded');
            $table->integer('progress_percent')->default(0);
            $table->timestamps();
        });
    }

    public function down(): void
    {
        Schema::dropIfExists('optimasi_models');
    }
};
