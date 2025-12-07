.PHONY: help init plan apply destroy test clean

help:
	@echo "ETL Pipeline Makefile"
	@echo ""
	@echo "Available targets:"
	@echo "  init     - Initialize Terraform"
	@echo "  plan     - Show Terraform plan"
	@echo "  apply    - Apply Terraform configuration"
	@echo "  destroy  - Destroy all resources"
	@echo "  test     - Upload test file and verify"
	@echo "  clean    - Clean up local files"

init:
	cd terraform && terraform init

plan:
	cd terraform && terraform plan

apply:
	cd terraform && terraform apply

destroy:
	@echo "Emptying S3 buckets..."
	@cd terraform && \
	RAW=$$(terraform output -raw raw_bucket_name 2>/dev/null) && \
	CLEAN=$$(terraform output -raw clean_bucket_name 2>/dev/null) && \
	[ -n "$$RAW" ] && aws s3 rm s3://$$RAW --recursive || true && \
	[ -n "$$CLEAN" ] && aws s3 rm s3://$$CLEAN --recursive || true
	cd terraform && terraform destroy

test:
	@echo "Uploading test file..."
	@cd terraform && \
	RAW=$$(terraform output -raw raw_bucket_name) && \
	aws s3 cp ../sample_data/input/sample.csv s3://$$RAW/
	@echo "Waiting for processing..."
	@sleep 5
	@echo "Checking clean bucket..."
	@cd terraform && \
	CLEAN=$$(terraform output -raw clean_bucket_name) && \
	aws s3 ls s3://$$CLEAN/processed/

clean:
	rm -rf terraform/.terraform
	rm -f terraform/*.tfstate*
	rm -f terraform/tfplan
	rm -f terraform/modules/**/*.zip
	find . -type d -name __pycache__ -exec rm -rf {} +
