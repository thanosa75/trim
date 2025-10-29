/**
 * TRIM Format Exceptions
 * 
 * Custom exception classes for TRIM encoding and decoding errors.
 */

/**
 * Base exception for all TRIM-related errors.
 */
export class TRIMError extends Error {
  constructor(message: string) {
    super(message);
    this.name = 'TRIMError';
    Object.setPrototypeOf(this, TRIMError.prototype);
  }
}

/**
 * Exception raised when encoding to TRIM format fails.
 */
export class TRIMEncodeError extends TRIMError {
  constructor(message: string) {
    super(message);
    this.name = 'TRIMEncodeError';
    Object.setPrototypeOf(this, TRIMEncodeError.prototype);
  }
}

/**
 * Exception raised when decoding from TRIM format fails.
 */
export class TRIMDecodeError extends TRIMError {
  constructor(message: string) {
    super(message);
    this.name = 'TRIMDecodeError';
    Object.setPrototypeOf(this, TRIMDecodeError.prototype);
  }
}