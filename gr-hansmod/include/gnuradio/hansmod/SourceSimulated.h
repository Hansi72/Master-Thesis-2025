/* -*- c++ -*- */
/*
 * Copyright 2025 gr-hansmod author.
 *
 * SPDX-License-Identifier: GPL-3.0-or-later
 */

#ifndef INCLUDED_HANSMOD_SOURCESIMULATED_H
#define INCLUDED_HANSMOD_SOURCESIMULATED_H

#include <gnuradio/hansmod/api.h>
#include <gnuradio/sync_block.h>

namespace gr {
namespace hansmod {

/*!
 * \brief <+description of block+>
 * \ingroup hansmod
 *
 */
class HANSMOD_API SourceSimulated : virtual public gr::sync_block
{
public:
    typedef std::shared_ptr<SourceSimulated> sptr;

    /*!
     * \brief Return a shared_ptr to a new instance of hansmod::SourceSimulated.
     *
     * To avoid accidental use of raw pointers, hansmod::SourceSimulated's
     * constructor is in a private implementation
     * class. hansmod::SourceSimulated::make is the public interface for
     * creating new instances.
     */
    static sptr make();
};

} // namespace hansmod
} // namespace gr

#endif /* INCLUDED_HANSMOD_SOURCESIMULATED_H */
